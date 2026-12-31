// Genesis 20. The actor is passed no task labels, group numbers, predictions or scores.
#include <cstdint>
#include <cassert>
#include <array>
#include <fstream>
#include <iostream>
#include <string>
#include <random>
#include <algorithm>
using namespace std;
using U=uint64_t;
int bit(U u,int i){return (u>>i)&1;}
int signbit_at(U u,int i){return 2*bit(u,i)-1;}

struct Store {
    int a[8]={},sum=0,k=0;
    void write(int v){
        sum+=v-a[k];a[k]=v;k=(k+1)%8;
    }
    int read(int j,int fallback) const {return a[j]?a[j]:fallback;}
};
struct Actor {
    Store mem[2][2][2];  // port, internal context, optional sign
    bool echo(U u,int p,bool split) const {
        int z=bit(u,1),v=split?bit(u,12):z;
        int x=bit(u,2),w=bit(u,6);
        int a=mem[p][z][x].read((u>>3)&7,signbit_at(u,10));
        int b=mem[p][v][w].read((u>>7)&7,signbit_at(u,11));
        return (2*x-1)*a==(2*w-1)*b;
    }
    int choose(mt19937_64 &rng,bool split,bool mirror,string *record) const {
        do{
            U u=rng();
            int p=bit(u,0);
            if(record)for(int j:{8,4,0})record->push_back("0123456789abcdef"[(u>>j)&15]);
            if(echo(u,p,split))return p^mirror;
        }while(true);
    }
    void absorb(int p,int z,int x,int y){mem[p][z][x].write(y);}
};
// Outside measure only. A tie is resolved by a fair sign.
int forecast(int sum,int coin){return sum==0?coin:(sum>0?1:-1);}
struct Reading {int z,x,y;};
Reading source(U u,char world,int polarity){
    int b=bit(u,0),c=bit(u,1);
    int z=world=='F'?bit(u,2):world=='S'?b:c;
    int x=b^c^1; // bit of (+/- B)*(+/- C)
    int y=polarity*signbit_at(u,world=='R'?3:0);
    return {z,x,y};
}
struct Tally {
    long long n=0,picked=0,before=0,after=0;
    void add(bool k,bool old,bool now){++n;picked+=k;before+=old;after+=now;}
    void emit(ostream &o)const{o<<n<<','<<picked<<','<<before<<','<<after;}
};
struct Mode {string label;char a,b;int seed;};
int main(){
    ifstream f("seeds.txt");
    U seeds[32];for(auto &seed:seeds)f>>seed;
    assert(f);
    const Mode modes[]={
        {"KR",'K','R',1},{"KS",'K','S',2},{"KF",'K','F',3},
        {"FR",'F','R',4},{"SR",'S','R',5},{"no_write",'K','R',6},
        {"mirror",'K','R',7},{"split",'K','R',8},{"balanced",'K','R',9},
        {"random",'K','R',10},{"denied",'K','R',1},{"random_KS",'K','S',11},
        {"random_KF",'K','F',12}
    };
    ofstream late("results/late.csv"),curve("results/curve.csv"),logs("results/tape.csv"),
        controls("results/controls.csv");
    late<<"mode,seed_index,block,n,chosen_first,base_hits,hint_hits\n";
    curve<<"mode,block,end,n,chosen_first,base_hits,hint_hits\n";
    logs<<"round,signals,proposals\n";
    controls<<"mode,id,pick0,pick1,pick2\n";
    for(auto spec:modes){
        string m=spec.label;
        bool primary=m=="KR"||m=="KS"||m=="KF";
        ofstream raw;
        if(primary){
            raw.open("results/lives_"+m+".csv");
            raw<<"id,block,first_port,picked,base_hits,hint_hits\n";
        }
        mt19937_64 source_rng(seeds[spec.seed-1]);
        Tally sums[3],timeline[3][13];
        for(int i=0;i<512;i++){
            // Separate actor and external random streams. One external word per round.
            mt19937_64 env(source_rng());
            mt19937_64 rng(source_rng());
            U polarity=env();
            Actor a;
            if(!primary)controls<<m<<','<<i;
            for(int j=0;j<3;j++){
                int first=(i+j)%2;
                Tally row;
                int epoch=0;
                for(int t=1;t<=4096;t++){
                    U u=env(); // generated for both ports, regardless of choice
                    string words;
                    bool log=(m=="KS" && !i);
                    int p=m.find("random")==0?int(rng()&1):
                        a.choose(rng,m=="split",m=="mirror",log?&words:nullptr);
                    Reading r[2];
                    for(int b=0;b<2;b++)
                        r[b]=source(u>>(b*8),b==first?spec.a:spec.b,signbit_at(polarity,b));
                    auto [z,x,y]=r[p];
                    auto &bank=a.mem[p][z];
                    int pre=forecast(bank[0].sum+bank[1].sum,signbit_at(u,21));
                    int post=m=="denied"?pre:forecast(bank[x].sum,signbit_at(u,22));
                    if(log){
                        int bits=32*p+16*z+8*x+4*(y>0)+2*(pre>0)+(post>0);
                        logs<<4096*j+t<<','<<bits<<','<<words<<'\n';
                    }
                    if(m!="no_write")a.absorb(p,z,x,y);
                    if(m=="balanced"){
                        // Yoked calibration control only. Also reveal the unchosen pair.
                        auto q=r[1-p];a.absorb(1-p,q.z,q.x,q.y);
                    }
                    while(t>(1<<epoch))++epoch;
                    timeline[j][epoch].add(p==first,pre==y,post==y);
                    if(t>2048){
                        row.add(p==first,pre==y,post==y);
                        sums[j].add(p==first,pre==y,post==y);
                    }
                }
                if(primary)raw<<i<<','<<j<<','<<first<<','<<row.picked<<','<<row.before<<','<<row.after<<'\n';
                else controls<<','<<row.picked;
            }
            if(!primary)controls<<'\n';
        }
        for(int j=0;j<3;j++){
            late<<m<<','<<spec.seed<<','<<j<<',';sums[j].emit(late);late<<'\n';
            for(int k=0;k<13;k++){
                curve<<m<<','<<j<<','<<(1<<k)<<',';timeline[j][k].emit(curve);curve<<'\n';
            }
        }
        if(primary)assert(raw);
        cout<<m<<" late picks / 1048576: "<<sums[0].picked<<' '<<sums[1].picked<<' '<<sums[2].picked<<endl;
    }
    assert(late && curve && logs && controls);
}

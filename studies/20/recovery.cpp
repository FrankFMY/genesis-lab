// Separate implementation of the pulse paths. Learning uses sensory triples only.
#include <random>
#include <fstream>
#include <cstdint>
#include <string>
#include <cassert>
#include <iostream>
using namespace std;
using Z=uint64_t;
struct Row{
    int a[8]={};
    void push(int y){
        for(int i=1;i<8;i++)a[i-1]=a[i];
        a[7]=y;
    }
    int sum()const{int n=0;for(int u:a)n+=u;return n;}
};
struct Memory{
    Row r[4][2][2]; // route, retained context, retrieved hint
    int pick(int n,mt19937_64 &motor)const{
        for(;;){
            Z u=motor();
            int p=u%n,z=u/4%2;
            auto pulse=[&](int k){
                unsigned a=(u>>k)&31;
                int y=r[p][z][a%2].a[(a/2)%8];
                if(y==0)y=a>=16?1:-1;
                return a%2?y:-y;
            };
            if(pulse(3)==pulse(8))return p;
        }
    }
    void write(int a,int z,int x,int y){r[a][z][x].push(y);}
};
struct Record{
    int n=0,port=0,diagnostic=0,base=0,hits=0;
    void add(bool f,bool route,bool h0,bool h1){
        ++n;port+=f;diagnostic+=route;base+=h0;hits+=h1;
    }
    void emit(ostream &o)const{o<<n<<','<<port<<','<<diagnostic<<','<<base<<','<<hits<<'\n';}
};
int predict(int s,int toss){return s==0?toss:s>0?1:-1;}
int coin(Z x,int i){return (x>>i)&1;}
int signof(int b){return b?1:-1;}
struct Link {int z,original,working,target;};
// Coupling: generate X,Y,Z by rearranging independent uniform coordinates.
// On a blocked read, (z,working,target) is identical under the two hypotheses.
Link sensor(Z u,int polarity,bool recovery,bool better){
    int z=coin(u,0),working=coin(u,1),y=signof(coin(u,2));
    int meaningful=(y*signof(z)*polarity>0);
    if(recovery)return {z,better?meaningful:working,working,y};
    // Both external laws are held fixed. Only the working copy is damaged.
    return {z,meaningful,better?meaningful:working,y};
}
int main(){
    ifstream seeds("seeds.txt");
    Z v[14];for(auto &u:v)seeds>>u;assert(seeds);
    ofstream reg("results/repair.csv"),mem("results/internal.csv"),time("results/transient.csv"),
             pairs("results/coupling.csv");
    for(auto *o:{&reg,&mem})*o<<"mode,id,block,n,port,route,base_hits,hint_hits\n";
    time<<"mode,block,end,n,port,route,base_hits,hint_hits\n";
    pairs<<"mode,block,rounds,choices_equal,data_equal,originals_differ\n";
    for(string mode:{"free","automatic","readback","early","blind"}){
        bool free=mode=="free",rec=free||mode=="automatic";
        int blocks=rec?5:3,n=free?4:2;
        mt19937_64 source(v[rec?12:13]);
        Record timeline[5][13],tot[5];
        int equal[5]={},data[5]={},diff[5]={};
        for(int i=0;i<512;i++){
            mt19937_64 env(source());
            mt19937_64 motor(source());
            Z sig=env();
            Memory a;
            for(int j=0;j<blocks;j++){
                bool on=rec && (j==1||j==2||j==4);
                int first=(i+(rec?(j==2||j==3):j))%2;
                Record late;
                int k=0;
                // At each blocked block compare opposite hidden assignments
                // starting from identical past memory and motor state.
                Memory twin=a;
                auto other=motor;
                for(int t=1;t<=4096;t++){
                    Z u=env();
                    int action=a.pick(n,motor),p=free?action/2:action;
                    bool diag=!free || action%2;
                    Z wire=u>>(p*8);
                    int s=signof(coin(sig,p));
                    auto L=sensor(wire,s,rec,p==first);
                    int retrieved=(on && diag)?L.original:L.working;
                    auto *row=a.r[action][L.z];
                    int pre=predict(row[0].sum()+row[1].sum(),signof(coin(u,17)));
                    int post=mode=="blind"?pre:predict(row[retrieved].sum(),signof(coin(u,18)));
                    if(rec && !on){
                        int q=twin.pick(n,other);
                        auto R=sensor(wire,s,true,p!=first);
                        assert(q==action && L.z==R.z && retrieved==R.working && L.target==R.target);
                        ++equal[j];++data[j];diff[j]+=L.original!=R.original;
                        twin.write(q,R.z,R.working,R.target);
                    }
                    a.write(action,L.z,mode=="early"?L.original:retrieved,L.target);
                    while(t>(1<<k))++k;
                    auto count=[&](Record &r){r.add(p==first,p==first && diag,pre==L.target,post==L.target);};
                    count(timeline[j][k]);
                    if(t>2048){count(late);count(tot[j]);}
                }
                ostream &out=rec?reg:mem;
                out<<mode<<','<<i<<','<<j<<',';late.emit(out);
            }
        }
        for(int j=0;j<blocks;j++){
            if(equal[j])pairs<<mode<<','<<j<<','<<4096*512<<','<<equal[j]<<','<<data[j]<<','<<diff[j]<<'\n';
            for(int k=0;k<13;k++){
                time<<mode<<','<<j<<','<<(1<<k)<<',';timeline[j][k].emit(time);
            }
            cout<<mode<<' '<<j<<" port route accuracy "<<double(tot[j].port)/tot[j].n<<' '
                <<double(tot[j].diagnostic)/tot[j].n<<' '<<double(tot[j].hits)/tot[j].n<<'\n';
        }
    }
    assert(reg && mem && time && pairs);
}

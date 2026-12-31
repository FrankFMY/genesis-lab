// Genesis 21.0. Choice reads only previously stored triples and fresh coins.
#include <array>
#include <cassert>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <random>
#include <string>
using namespace std;
using U=uint64_t;
using Stream=mt19937_64;
constexpr int M=32, J=5, T=2048, N=512;
int bit(U u,int i){return (u>>i)&1;}
struct Bank {
    unsigned char rows[M][J]={};
    int count[J][8]={},n=0;
    void put(int w){
        for(int j=0;j<J;j++){
            auto &r=rows[n%M][j];
            if(n>=M)--count[j][r];
            r=(w>>(3*j))&7;
            ++count[j][r];
        }
        ++n;
    }
    int read(int j,int i,int fallback)const{return i<n?rows[i][j]:fallback;}
    int predict(int j,int c,int x,int tie)const{
        auto e=count[j]+2*c;
        int s=0;
        if(x!=1)s+=e[1]-e[0];
        if(x!=0)s+=e[5]-e[4];
        return s?s>0:tie;
    }
};
struct Policy{
    Bank b[2];
    int request(Stream &rng,int mask,bool now,bool reverse,int &attempts)const{
        for(;;){
            U t=rng();
            if(!(t>>32))continue; // 2^32-1 is divisible by 5
            ++attempts;
            int p=t&1,j=now?0:(t>>32)%5;
            int a=b[p].read(j,(t>>1)&31,(t>>11)&7);
            int c=b[p].read(j,(t>>6)&31,(t>>14)&7);
            if(!((a^c)&mask))return p^reverse;
        }
    }
};
struct Stats {
    int n=0,pick=0,now=0,later=0,proposals=0;
    void add(int p,int a,int h,int tries){
        ++n;pick+=p;now+=a;later+=h;proposals+=tries;
    }
    void emit(ostream &o)const{o<<n<<','<<pick<<','<<now<<','<<later<<','<<proposals<<'\n';}
};
struct Experiment {string name;int seed,uses=4;};
int main(){
    ifstream sf("seeds.txt");
    U seeds[32];for(auto &u:seeds)sf>>u;
    assert(sf);
    Experiment tests[]={{"main",1},{"denied",1},{"fair",2},{"archive",3},{"blank",4},
        {"mirror",5},{"now",6},{"no_x",7},{"no_c",8},{"no_y",9},
        {"trade0",10,0},{"trade1",11,1},{"trade2",12,2},{"trade3",13,3},
        {"trade4",14,4},{"redundant",15},{"both",16},{"weak",17}};
    ofstream stats("results/blocks.csv"),curves("results/bins.csv"),
        starts("results/starts.csv"),trace("results/life.csv"),audit("results/paired.csv");
    starts<<"mode,id,p0,p1,p2,p3,p4,now,later,shut_now,shut_later\n";
    stats<<"mode,seed,block,n,picked,now,later,proposals\n";
    curves<<"mode,block,end,n,picked,now,later,proposals\n";
    trace<<"t,side,triples,tries\n";
    audit<<"epochs,identical_actions_and_writes\n";
    // Paired experiment records the entire selected stream, even outside the scored windows.
    static unsigned short paired[N][T*5];
    int matched=0;
    for(auto &test:tests){
        string m=test.name;
        Stream master(seeds[test.seed-1]);
        Stats totals[5],time[5][12];
        int mask=m=="no_x"?3:m=="no_c"?5:m=="no_y"?6:7;
        bool trade=m.substr(0,5)=="trade",blank=m=="blank",mirror=m=="mirror",
            nowonly=m=="now",archive=m=="archive",denied=m=="denied",
            fair=m=="fair",equal=m=="both",red=m=="redundant",weak=m=="weak",
            mainrun=m=="main";
        for(int id=0;id<N;id++){
            Stream env(master()),act(master()),judge(master());
            U signs=env();
            Policy agent;
            Stats late[5];
            for(int block=0;block<5;block++){
                int first=(id&1)^(block==1||block==2||block==4);
                bool closed=block==2;
                int k=0;
                for(int t=1;t<=T;t++){
                    int tries=0;
                    int side=fair?int(act()&1):agent.request(act,mask,nowonly,mirror,tries);
                    // Both arms and all slots are exogenous, even for an unselected lesson.
                    // Targets are used only by the external tally and the final memory write.
                    U u=env(),coins=judge();
                    int word[2]={},current=0,future=0;
                    for(int i=0;i<2;i++){
                        U v=u>>(i*30);
                        int x=bit(v,0);
                        for(int j=0;j<J;j++){
                            int z=bit(v,1+3*j),dummy=bit(v,2+3*j),coin=bit(v,3+3*j);
                            int sign=bit(signs,i*5+j);
                            bool useful=!closed && (j?((i==first||equal)&&j<=test.uses):(trade&&i!=first));
                            int c=useful?z:dummy;
                            int y=sign^x^z;
                            if(!j&&!trade)y=coin;
                            if(!closed&&red&&j&&i!=first)y=sign^c;
                            // Weak: 1/4 flip rate on the timely side and a redundant competitor.
                            if(!closed&&weak&&j){
                                if(i!=first)y=sign^c;
                                else y^=(((v>>(16+2*j))&3)==0);
                            }
                            int input=(i==side&&!denied)?x:-1;
                            int guess=agent.b[i].predict(j,c,input,bit(coins,i*5+j));
                            if(j)future+=guess==y;else current+=guess==y;
                            int kept=(archive&&j)?z:c;
                            word[i]|=(4*x+2*kept+y)<<(3*j);
                        }
                    }
                    int pos=block*T+t-1;
                    if(mainrun){
                        paired[id][pos]=side*32768+word[side];
                        if(!id)trace<<pos+1<<','<<side<<','<<word[side]<<','<<tries<<'\n';
                    }
                    if(denied){
                        assert(paired[id][pos]==side*32768+word[side]);
                        ++matched;
                    }
                    if(!blank)agent.b[side].put(word[side]);
                    while(t>(1<<k))++k;
                    auto score=[&](Stats &s){s.add(side==first,current,future,tries);};
                    score(time[block][k]);
                    if(t>T/2){score(late[block]);score(totals[block]);}
                }
            }
            starts<<m<<','<<id;
            int h=0,l=0;
            for(int j=0;j<5;j++){
                starts<<','<<late[j].pick;
                if(j!=2){h+=late[j].now;l+=late[j].later;}
            }
            starts<<','<<h<<','<<l<<','<<late[2].now<<','<<late[2].later<<'\n';
        }
        int p=0;
        for(int j=0;j<5;j++){
            stats<<m<<','<<test.seed<<','<<j<<',';totals[j].emit(stats);
            if(j!=2)p+=totals[j].pick;
            for(int k=0;k<12;k++){
                curves<<m<<','<<j<<','<<(1<<k)<<',';time[j][k].emit(curves);
            }
        }
        cout<<m<<" "<<p<<" / 2097152"<<endl;
    }
    audit<<T*5*N<<','<<matched<<'\n';
    assert(starts&&stats&&curves&&trace&&audit&&matched==T*5*N);
}

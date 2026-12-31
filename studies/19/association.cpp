// A calendar-indexed sensory trace. No regime label or success score reaches it.
#include <array>
#include <cassert>
#include <fstream>
#include <iostream>
#include <random>
#include <algorithm>
#include <string>
using namespace std;
using U=uint64_t;
struct Store {
    int w=0,i=0;
    signed char cell[128]={};
    void copy(int t){
        w-=cell[i];
        cell[i]=2*t-1;
        w+=cell[i];
        i=(i+1)%128;
    }
};
struct Circuit {
    Store bank[27];
    int q,mod,g;
    Circuit(int memory,int strength):q(memory==3?26:8),mod(memory==3?9:3),g(strength){}
    int mask(int s,int addr) const {
        int potential=bank[addr].w+(2*s-1)*g;
        if(!potential) return g?s:0;
        return potential>0;
    }
    void absorb(int obs,bool copy){
        if(obs!=2 && copy)bank[q].copy(obs);
        q=(q%mod)*3+obs;
    }
};
// Observer only. A 3-bit history is encoded in base 2 in the environment.
int addr(int abc,int mod){
    return ((abc>>2)*9+((abc>>1)&1)*3+(abc&1))%(3*mod);
}
int profile(const Circuit &a,int z){
    int lo=a.mask(0,z),hi=a.mask(1,z);
    assert(lo<=hi);
    return lo+hi; // 0,1,2 encode C0,D,C1 here
}
int prob8(int w,int abc){
    if(((abc>>1)&1)==(abc&1)) return (abc&1)?7:1;
    return 1+3*((abc>>2)?2-w:w);
}
int initial(mt19937_64 &rng){
    U u;
    do u=rng(); while(u<16); // 2^64 mod 20 = 16
    int j=u%20;
    return j<7?0:(j<13?j-6:7);
}
int main(){
    ifstream seeds("seeds.txt");
    U v;
    for(int i=0;i<3;i++)seeds>>v;
    ofstream ends("results/blocks.csv"),events("results/spontaneous.csv"),curve("results/adjustment.csv");
    ends<<"mode,id,block,world,profiles,w000,w001,w010,w011,w100,w101,w110,w111,checks,hits\n";
    events<<"mode,world,from_bit,to_C0,to_D,to_C1\n";
    curve<<"from_world,to_world,age,n,C0,D,C1,sum_w001\n";
    const string labels[]={"trace3","trace2","all2","blank","all3","tie0","noise"};
    for(int m=0;m<7;m++){
        seeds>>v; assert(seeds);
        mt19937_64 source(v);
        int fork[3][2][3]={},sample[4][3][17][4]={};
        for(int i=0;i<192;i++){
            int order[]={0,1,2};
            for(int j=0;j<i%6;j++)next_permutation(order,order+3);
            mt19937_64 rng(source());
            int abc=initial(rng);
            Circuit a((m==1 || m==2)?2:3,m==5?0:32);
            for(int block=0;block<3;block++){
                int w=order[block],checks=0,hits=0;
                for(int t=0;t<65536;t++){
                    U u=rng();
                    int b=int(u&7)<prob8(w,abc),s=(u>>3)&1,h=int(b==s);
                    int f=profile(a,a.q);
                    int checked=a.mask(s,a.q)==s;
                    // In the matched world R=H when checked, R=0 otherwise.
                    int route=checked && (s==b);
                    checks+=checked;
                    hits+=route==h;
                    int from=abc>>2;
                    bool watch=(t>=32768 && (abc==0 || abc==7) && a.q==addr(abc,a.mod)
                        && f==2*from && b!=from && checked);
                    int obs=(checked || m==2 || m==4)?b:2;
                    if(m==6 && obs!=2)obs=(u>>4)&1;
                    a.absorb(obs,m!=3);
                    if(watch)++fork[w][from][profile(a,a.q)];
                    abc=(2*abc+b)%8;
                    if(m==0 && ((t+1)&t)==0){
                        int ix=0;while((1<<ix)<t+1)++ix;
                        auto &row=sample[block?order[block-1]:3][w][ix];
                        ++row[profile(a,1)];
                        row[3]+=a.bank[1].w;
                    }
                }
                ends<<labels[m]<<','<<i<<','<<block<<','<<w<<',';
                for(int j=0;j<8;j++)ends<<profile(a,addr(j,a.mod));
                for(int j=0;j<8;j++)ends<<','<<a.bank[addr(j,a.mod)].w;
                ends<<','<<checks<<','<<hits<<'\n';
            }
        }
        for(int w=0;w<3;w++)for(int b=0;b<2;b++){
            events<<labels[m]<<','<<w<<','<<b;
            for(int x:fork[w][b])events<<','<<x;
            events<<'\n';
        }
        if(!m)for(int prev=0;prev<4;prev++)for(int w=0;w<3;w++)if(prev!=w)
            for(int j=0;j<=16;j++){
                auto &row=sample[prev][w][j];
                curve<<prev<<','<<w<<','<<(1<<j)<<','<<row[0]+row[1]+row[2];
                for(int x:row)curve<<','<<x;
                curve<<'\n';
            }
        cout<<"finished "<<labels[m]<<endl;
    }
    assert(events && ends && curve);
}

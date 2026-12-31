// Out-of-sample diagnostics. The first uses calendar-time Markov chains.
// The second returns to a source after a different one with random block sizes.
#include <fstream>
#include <random>
#include <algorithm>
#include <cassert>
#include <string>
using namespace std;
using Z=uint64_t;
struct Input{
    int sum=0,at=0;
    int a[128]={};
    void add(int b){
        sum+=2*b-1-a[at];
        a[at]=2*b-1;
        at=(at+1)%128;
    }
    int want(int s) const {return sum>32?1:sum< -32?0:s;}
    int profile() const {return want(0)+want(1);}
};
void revisit(mt19937_64 &master){
    ofstream out("results/return.csv");
    out<<"id,leg,world,length,w001,w110,p001,p110,checks,hits\n";
    for(int id=0;id<192;id++){
        int a=id%6/2,b=(a+1+id%2)%3;
        mt19937_64 rng(master());
        Input trace[27];
        int q=26;
        Z z;do z=rng();while(z<16);
        int history=clamp(int(z%20)-6,0,7);
        for(int leg=0;leg<3;leg++){
            int mode=leg==1?b:a;
            int len=32768+(rng()&32767),checks=0,hits=0;
            int table[]={1,1+3*mode,1+3*mode,7,1,7-3*mode,7-3*mode,7};
            for(int t=0;t<len;t++){
                int live=rng()&1;
                int signal=int(rng()%8)<table[history];
                int s=signal^1^live;
                bool take=trace[q].want(s)==s;
                if(take)trace[q].add(signal);
                checks+=take;
                hits+=take || !live;
                q=(3*q+(take?signal:2))%27;
                history=(2*history+signal)%8;
            }
            out<<id<<','<<leg<<','<<mode<<','<<len<<','<<trace[1].sum<<','<<trace[12].sum
               <<','<<trace[1].profile()<<','<<trace[12].profile()<<','<<checks<<','<<hits<<'\n';
        }
    }
    assert(out);
}
void simulate(mt19937_64 &rng){
    ofstream out("results/simulation.csv");
    out<<"h16,e16,world,n,checks,hits,D\n";
    for(int h:{1,4,8})for(int e:{0,2,8})for(int old=0;old<=1;old++){
        const int n=2000000;
        int p=0,q=0,d=0,checks=0,hits=0;
        for(int i=-2048;i<n;i++){
            Z u=rng();
            int b=p^(int(u&15)<e),live=(u>>4)&1;
            int s=live?b:(old?int((u>>5)&1):1-b);
            int t=live?b:1-s;
            int quer=(q==2 || s==q);
            int route=quer && s==t;
            if(i>=0){d+=q==2;checks+=quer;hits+=route==live;}
            if(quer)q=(q==2 || q==t)?t:2;
            if(int((u>>6)&15)<h)p^=1;
        }
        out<<h<<','<<e<<','<<(old?"independent":"matched")<<','<<n<<','<<checks<<','<<hits<<','<<d<<'\n';
    }
    assert(out);
}
int main(){
    ifstream seeds("seeds.txt");
    Z z;for(int i=0;i<11;i++)seeds>>z;
    mt19937_64 r(z);simulate(r);
    seeds>>z;assert(seeds);
    mt19937_64 ret(z);revisit(ret);
}

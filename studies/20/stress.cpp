// Out-of-design base-rate and higher-order failures. A separate sampler
// integrates out internal retries exactly, without changing the observation law.
#include <cstdint>
#include <string>
#include <fstream>
#include <random>
#include <cassert>
#include <iostream>
using namespace std;
using Z=uint64_t;
struct Bin {
    int a[8]={},sum=0,k=0;
    void put(int y){sum+=y-a[k];a[k]=y;k=(k+1)%8;}
};
struct Arm {
    Bin b[4][2];
    int rate(int d)const{
        int u=d*256;
        for(int z=0;z<d;z++){
            int t=b[z][1].sum-b[z][0].sum;
            u+=t*t;
        }
        return u;
    }
};
int main(){
    ifstream seeds("seeds.txt");
    ofstream out("results/stress.csv");
    out<<"mode,seed_index,n,rounds,pick0,hits0,hits1,above_half\n";
    Z v;for(int j=0;j<18;j++)seeds>>v;
    int index=18;
    for(string mode:{"replicate","hidden","extra_bit","rare","common"}){
        seeds>>v;assert(seeds);
        mt19937_64 master(v);
        int d=mode=="extra_bit"?4:2;
        long long calls=0,hits[2]={},above=0;
        bool biased=mode=="rare"||mode=="common";
        for(int i=0;i<256;i++){
            mt19937_64 rng(master());
            Arm a[2];
            int picked=0;
            for(int t=0;t<32768;t++){
                int r0=a[0].rate(d),r1=a[1].rate(d);
                Z n=r0+r1,coin,cut=(Z(0)-n)%n;
                do coin=rng();while(coin<cut);
                int p=coin%n>=Z(r0);
                Z u=rng();
                int z=u&1,h=(u>>1)&1,x=(u>>2)&1;
                if(mode=="rare" && !p)x=((u>>2)&63)==0;
                int q=z+(d==4?2*h:0);
                int y=z^x;
                if(!p && (mode=="hidden"||mode=="extra_bit"))y^=h;
                if(p)y^=biased?(((u>>9)&3)==0):int((u>>9)&1);
                int value=a[p].b[q][x].sum;
                int prediction=value==0?int((u>>11)&1):value>0;
                if(t>=16384){picked+=p==0;hits[p]+=prediction==y;}
                a[p].b[q][x].put(2*y-1);
            }
            calls+=picked;above+=picked>8192;
        }
        out<<mode<<','<<++index<<",256,4194304,"<<calls<<','<<hits[0]<<','<<hits[1]<<','<<above<<'\n';
    }
    assert(out);
}

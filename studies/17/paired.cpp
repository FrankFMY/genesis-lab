// Post-hoc diagnostic of the largest marginal discrepancy in trials.csv.
// A separate generator and paired random numbers for the two coding conventions.
#include <array>
#include <cassert>
#include <cstdint>
#include <fstream>
#include <random>
#include <iostream>
using namespace std;

int main(){
    ifstream seeds("seeds.txt");
    uint64_t raw;
    seeds>>raw;
    uint32_t seed=uint32_t(raw>>32);
    mt19937 gen(seed);
    constexpr int n=1000000, end=24;
    array<int,end> hits{};
    for(int k=0;k<n;k++){
        // Each stored value is a signed table index in 0..3, with 4 silent.
        int a[2][4]={{4,4,4,4},{4,4,4,4}};
        int b[2][4]={{4,4,4,4},{4,4,4,4}};
        for(int t=0;t<end;t++){
            int f[5]={},r[5]={};
            for(int j=0;j<4;j++) r[j^1]=f[j]=(gen()>>31)?1:-1;
            int first=gen()>>31, gain=(gen()>>31)?1:-1;
            int h1=gen()>>29, h2=gen()>>28;
            auto sample=[&](int mem[][4],int code[]){
                int x=0,y=0;
                for(int j=0;j<4;j++){x+=code[mem[0][j]];y+=code[mem[1][j]];}
                int hidden=(h1<4+gain*(first?y:x))?1:-1;
                return int(h2>=8+gain*hidden*(x-y));
            };
            int tag=sample(a,f);
            assert(tag==sample(b,r));
            hits[t]+=!tag;
            int u=gen()>>31, x=gen()>>31;
            int y=tag?x:u;
            for(int j=0;j<3;j++){
                a[tag][j]=a[tag][j+1]; b[tag][j]=b[tag][j+1];
            }
            a[tag][3]=2*u+y;
            b[tag][3]=2*u+(1-y);
        }
    }
    ofstream out("results/paired.csv");
    out<<"seed,trial,runs,matched,disagreements\n";
    for(int i=0;i<end;i++)out<<seed<<','<<i+1<<','<<n<<','<<hits[i]<<",0\n";
    cout<<"Paired diagnostic: "<<hits.back()<<" / "<<n<<'\n';
    out.close();
    if(!out)return 2;
}

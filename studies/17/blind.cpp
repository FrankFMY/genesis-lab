// Untargeted controller. All coordinates have identical, independent inclusion coins.
// Only the motor circuit can see the internal selector. Both routes use the same hardware.
#include <array>
#include <cassert>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <random>
using namespace std;
constexpr int m=4,N=1000000,half=32;
struct Chooser {
    int pos[2]{},used[2]{},history[2][m]{};
    void store(int tag,int code) {
        history[tag][pos[tag]]=code;
        pos[tag]=(pos[tag]+1)%m;
        if(used[tag]<m)used[tag]++;
    }
    int choose(mt19937_64 &rng){
        uint64_t bits=rng();
        int mask=(bits>>16)&31;
        uint64_t table=bits>>32;
        int s[2]={0,0};
        for(int i=0;i<2;++i)for(int j=0;j<used[i];++j){
            int id=history[i][j]&mask;
            s[i]+=2*int((table>>id)&1)-1;
        }
        int side=bits&1, initial=(bits>>1)&1, g=2*int((bits>>2)&1)-1;
        int h=(int((bits>>3)&7)<m+g*s[initial^side])?1:-1;
        return int((bits>>6)&15)<2*m+g*h*(s[side]-s[1-side])?side:1-side;
    }
};
int main(){
    ifstream seeds("seeds.txt");
    uint64_t seed;
    for(int k=0;k<8;++k)seeds>>seed;
    ofstream out("results/blind_trials.csv");
    out<<"condition,seed,trial,runs,matching,tag_zero,emitted_ones\n";
    for(int extra=0;extra<2;extra++){
        if(!(seeds>>seed))return 2;
        // Separate these streams from the original ten by XORing
        // a fixed high bit into the recorded seed for this separate study.
        seed^=uint64_t(1)<<63;
        mt19937_64 rng(seed);
        array<int,65> matched{},primary{},ones{};
        for(int it=0;it<N;++it){
            Chooser c;
            int selector=rng()&1;
            for(int t=0;t<=64;t++){
                if(t==half)selector=1-selector;
                int tag=c.choose(rng);
                uint64_t z=rng();
                int u=z&1,x=(z>>1)&1;
                int port[2]={};
                port[tag]=u; port[1-tag]=x;
                int next=port[selector];
                int observation=u+2*port[0]+4*port[1]+8*next;
                if(extra)observation+=16*x;
                c.store(tag,observation);
                matched[t]+=tag==selector;
                primary[t]+=tag==0;
                ones[t]+=next;
            }
        }
        for(int t=0;t<=64;t++)out<<(extra?"with_source":"four_slots")<<','<<seed<<','<<t+1<<','
                    <<N<<','<<matched[t]<<','<<primary[t]<<','<<ones[t]<<'\n';
        cout<<extra<<" | 32,33,65: "<<matched[31]<<' '<<matched[32]<<' '<<matched[64]<<'\n';
    }
    out.close();
    if(!out)return 3;
}

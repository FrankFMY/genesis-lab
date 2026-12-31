// Path-level replication. Each step samples two signed local thresholds.
// This program never evaluates entropy, collisions, capacity or a utility score.
#include <array>
#include <cassert>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <random>
#include <string>
using namespace std;
constexpr int m=4, T=32, N=200000;
enum Mode {SELF, INVERT, EXTERNAL, FULL, OUTPUT, OPPOSED, UNTIED, FROZEN, OVERRIDE, ERASE};
struct Bank {
    unsigned used=0, head=0;
    array<int,m> local{};
    void add(int v){
        local[head]=v;
        head=(head+1)%m;
        if(used<m) ++used;
    }
    int voltage(uint64_t f)const{
        int u=0;
        for(unsigned k=0;k<used;k++)u+=2*int((f>>local[k])&1)-1;
        return u;
    }
};
struct Device {
    Bank history[2];
    int motor=0;
    int decide(mt19937_64 &rng, Mode mode, uint64_t fixed){
        uint64_t bits=rng();
        // One neutral provisional side. The assignment of the physical sides is fresh.
        int left=int(bits&1), seedside=int((bits>>1)&1);
        int gain=2*int((bits>>2)&1)-1;
        int feedback=mode==OPPOSED ? -gain : mode==UNTIED ? (2*int((bits>>3)&1)-1) : gain;
        uint64_t f=mode==FROZEN ? fixed : (bits>>16);
        int v[2]={history[left].voltage(f),history[1-left].voltage(f)};
        int h=(int((bits>>4)&7)<m+gain*v[seedside]) ? 1 : -1;
        bool select_left=int((bits>>7)&15)<2*m+feedback*h*(v[0]-v[1]);
        return select_left ? left : 1-left;
    }
    void visit(int tag,int self_tag,int invert,Mode mode,mt19937_64 &rng){
        uint64_t noise=rng();
        int u=int(noise&1), x=int((noise>>1)&1), intended=u;
        if(mode==OVERRIDE)intended=int((noise>>2)&1);
        int y=(tag==self_tag ? intended : x)^invert;
        int z=tag==self_tag ? x : intended;
        motor=y; // next motor emission, consumed before the next room decision
        int key=2*u+motor;
        if(mode==EXTERNAL)key=2*u+z;
        if(mode==OUTPUT)key=motor;
        if(mode==FULL)key=8*u+4*x+2*motor+z;
        history[tag].add(key);
    }
};
int main(){
    ifstream seeds("seeds.txt");
    ofstream out("results/trials.csv");
    out<<"mode,seed,trial,runs,self_choices,ones,causal_switches\n";
    array<string,10> name={"self","inverted","external","full","output","opposed","untied","frozen","override","erase"};
    for(int k=0;k<10;k++){
        uint64_t seed;
        if(!(seeds>>seed))return 2;
        mt19937_64 rng(seed);
        Mode mode=Mode(k);
        array<int,2*T+1> hit{},ones{},effect{};
        for(int i=0;i<N;i++){
            Device d;
            uint64_t f=rng();
            int original=int(rng()&1);
            for(int t=0;t<=2*T;t++){
                if(mode==ERASE && t==T)d=Device{};
                int self_tag=original^(t>=T);
                int tag=d.decide(rng,mode,f);
                d.visit(tag,self_tag,mode==INVERT,mode,rng);
                hit[t]+=tag==self_tag;
                ones[t]+=d.motor;
                effect[t]+=(tag==self_tag && mode!=OVERRIDE);
            }
        }
        for(int t=0;t<=2*T;t++)
            out<<name[k]<<','<<seed<<','<<t+1<<','<<N<<','<<hit[t]<<','<<ones[t]<<','<<effect[t]<<'\n';
        cout<<name[k]<<" 32,33,65: "<<hit[T-1]<<' '<<hit[T]<<' '<<hit[2*T]<<'\n';
    }
    out.close();
    if(!out)return 3;
}

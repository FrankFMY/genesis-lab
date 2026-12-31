// Exploratory development. No outcome, route score or truth label enters the latch.
// Each blank local instruction consolidates after two identical draws on two visits
// to the same memory state. After latching, a code never changes in this lifetime.
#include <cstdint>
#include <array>
#include <random>
#include <fstream>
#include <iostream>
#include <cassert>
using namespace std;
using Z=uint64_t;
struct Latch{
    int last=-1,locked=-1;
    int use(mt19937_64 &rng){
        if(locked>=0)return locked;
        Z z;do {z=rng();}while(z<4); // 2^64 mod 6 = 4
        int code=z%6;
        if(last==code)locked=code;
        last=code;
        return code;
    }
};
using Agent=array<Latch,9>;
int insert_bit(int q,int d,int r){
    return d ? 3*(r+1)+q%3 : 3*(q/3)+r+1;
}
int run(Agent &agent,mt19937_64 &rng,int w,int epoch){
    // w in {0,1,2}, respectively passive polarity 0, passive polarity 1 and live.
    int q=0;
    for(int tick=0;tick<epoch;tick++){
        int d=agent[q].use(rng)/2;
        if(d==2)return tick;
        int x=rng()&1,u=x^d;
        int y=w==2?u:x^w;
        q=insert_bit(q,x^u,x^y);
    }
    return epoch;
}
bool passed(const Agent &agent,int first){
    for(int w=0;w<3;w++){
        int y=w==2?first:w;
        int q=insert_bit(0,first,y);
        int a=agent[q].locked;
        if(y!=first){
            if(a!=4)return false;
        }else{
            if(a<0||a/2!=1-first)return false;
            int r=insert_bit(q,1-first,w==2?1-first:w);
            if(agent[r].locked!=4+int(w==2))return false;
        }
    }
    return true;
}
bool stable(const Agent &agent,int epoch){
    // Once each world only reaches fixed instructions, no future episode can change the table.
    for(int w=0;w<3;w++){
        int q=0;
        for(int tick=0;tick<epoch;tick++){
            int cmd=agent[q].locked;
            if(cmd<0)return false;
            int d=cmd/2;
            if(d==2)break;
            int next=insert_bit(q,d,w==2?d:w);
            if(next==q)break;
            q=next;
        }
    }
    return true;
}
struct Record{int stable=0,free=0,history=0,start=0;long long stopMismatch=0,stopSame=0;};
void batch(Z seed,int ticks,ofstream& out,ofstream& sample){
    mt19937_64 rng(seed);
    constexpr int N=1000000,levels=11;
    int ages[levels]={0,1,2,4,8,16,32,64,128,256,512};
    Record results[levels];
    int emitted=0;
    for(int k=0;k<N;k++){
        Agent agent{};
        bool fixed=false;int age=0;
        for(int j=0;j<levels;j++){
            Record &m=results[j];
            if(!fixed){
                while(age<ages[j]){
                    int z=rng()&3;
                    run(agent,rng,z>=2?2:z,ticks);
                    age++;
                }
                fixed=stable(agent,ticks);
            }
            m.stable+=fixed;
            int init=agent[0].locked;
            m.start+=init>=0;
            auto stop=[&](int i){int v=agent[i].locked;return v<0?1:3*(v>=4);};
            m.stopMismatch+=stop(2)+stop(3);
            m.stopSame+=stop(1)+stop(6);
            if(init>=0&&init<4&&passed(agent,init/2)){
                m.free++;
                bool all=passed(agent,1-init/2);
                m.history+=all;
                if(j==levels-1 && emitted<5){
                    sample<<ticks<<','<<k<<','<<all;
                    for(auto a:agent)sample<<','<<a.locked;
                    sample<<'\n';emitted++;
                }
            }
        }
    }
    for(int j=0;j<levels;j++){
        auto r=results[j];
        out<<ticks<<','<<seed<<','<<ages[j]<<','<<N<<','<<r.start<<','<<r.stable<<','<<r.free
           <<','<<r.history<<','<<r.stopMismatch<<','<<r.stopSame<<','<<6*N<<'\n';
    }
    cout<<"Epoch "<<ticks<<" | stable "<<results[10].stable<<" | free "<<results[10].free
        <<" | history "<<results[10].history<<'\n';
}
int main(){
    ifstream seeds("seeds.txt");
    ofstream s("results/development.csv"),f("results/examples.csv");
    s<<"ticks,seed,episodes,n,first_frozen,stable,free,history,stop_mismatch,stop_agree,den\n";
    f<<"ticks,zero_based_agent,history,q0,q1,q2,q3,q4,q5,q6,q7,q8\n";
    Z seed;
    for(int i=0;i<5;i++)seeds>>seed;
    for(int ticks:{8,3,16}){
        if(!(seeds>>seed))return 2;
        batch(seed,ticks,s,f);
    }
    s.close();f.close();if(!s||!f)return 3;
}

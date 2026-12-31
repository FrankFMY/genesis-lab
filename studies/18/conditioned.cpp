// Stratified follow-up. Every instruction stream is conditioned on its eventual
// winner matching a uniformly drawn passing table. This is not a new unselected cohort.
#include <fstream>
#include <random>
#include <array>
#include <vector>
#include <algorithm>
#include <cstdint>
#include <iostream>
#include <cassert>
using namespace std;
using Z=uint64_t;
struct Stream{
    vector<int> code;
    int at[2]={0,0};
    void build(mt19937_64 &rng,int wanted){
        code.clear();at[0]=at[1]=0;
        for(;;){
            Z z;do {z=rng();}while(z<4);
            code.push_back(z%6);
            if(code.size()>1&&code.back()==code[code.size()-2])break;
        }
        // Exchange the last symbol with the target through the WHOLE sequence.
        // Conditional on the original final label the distribution is equivariant.
        int last=code.back();
        if(wanted>=0)for(int &x:code){
            if(x==wanted)x=last;else if(x==last)x=wanted;
        }
        assert(wanted<0||code.back()==wanted);
    }
    bool done(int j)const{return at[j]==int(code.size());}
    int use(int j){return done(j)?code.back():code[at[j]++];}
};
using Controller=array<Stream,9>;
constexpr int M=1000000, horizon=512;
int main(){
    ifstream seeds("seeds.txt");
    Z seed=0;for(int j=0;j<9;j++)if(!(seeds>>seed))return 2;
    mt19937_64 rng(seed);
    Controller a;
    int total[2]={},full[2]={};
    int curve[2][horizon+1]={};int events[2][horizon+1]={};
    for(int k=0;k<M;k++){
        int goal[9]={int(rng()&3),2+int(rng()&1),4,4,4,-1,int(rng()&1),5,4};
        for(int i=0;i<9;i++)a[i].build(rng,goal[i]);
        bool finished[2]={};
        for(int t=1;t<=horizon;t++){
            int z=rng()&3,w=z>1?2:z;
            int overrideDir=rng()&1;
            for(int j=0;j<2;j++)if(!finished[j]){
                int q=0;
                for(int s=0;s<8;s++){
                    int d=a[q].use(j)/2;
                    if(j&&s==0)d=overrideDir; // counterfactual exposure control only
                    if(d==2)break;
                    int r=w==2?d:w;
                    q=d?3*(1+r)+q%3:3*(q/3)+1+r;
                }
                bool complete=true;
                for(int i:{0,1,2,3,4,6,7,8})complete&=a[i].done(j);
                if(complete){
                    curve[j][t]++;full[j]++;finished[j]=true;
                }else if(!j&&a[0].done(j)){
                    // Either other singleton is forever unreachable after the first instruction freezes.
                    int other=1-goal[0]/2;
                    if(!a[other?3:1].done(j)||!a[other?6:2].done(j)){
                        finished[j]=true;events[j][t]++;
                    }else if(a[goal[0]/2?3:2].done(j)&&!a[other?8:4].done(j)){
                        // Once the first mismatch parks, the remaining passive pair cannot be created.
                        finished[j]=true;events[j][t]++;
                    }
                }
            }
            if(finished[0]&&finished[1])break;
        }
        for(int j=0;j<2;j++)total[j]+=finished[j];
    }
    ofstream f("results/conditional.csv");
    f<<"mode,seed,episodes,n,complete,unreachable,pending\n";
    for(int j=0;j<2;j++){
        int yes=0,no=0;
        for(int t=1;t<=horizon;t++){
            yes+=curve[j][t];no+=events[j][t];
            if(!(t&(t-1)))f<<(j?"forced_first":"own")<<','<<seed<<','<<t<<','<<M<<','<<yes<<','<<no<<','<<M-yes-no<<'\n';
        }
        assert(yes==full[j]&&yes+no==total[j]);
        cout<<j<<" | conditioned passes "<<yes<<", undecided "<<M-yes-no<<'\n';
    }
    f.close();if(!f)return 3;
}

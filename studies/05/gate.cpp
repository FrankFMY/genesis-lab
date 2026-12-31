#include "world.h"
#include <sstream>
#include <iomanip>
#include <vector>
using Gate=array<int,12>; // index 2*s+coin, value 2*target+probe
struct Rng {
    mt19937_64 eng;
    int operator()(int z){uint64_t top=UINT64_MAX-UINT64_MAX%z,k;do{k=eng();}while(k>=top);return int(k%z);}
    Gate fresh(){Gate d;for(auto& x:d)x=(*this)(12);return d;}
    Gate child(Gate d){
        for(int j=0;j<10;j++){
           int &a=d[(*this)(12)], mode=(*this)(3);
           if(mode==0)a=(*this)(6)*2+a%2;
           if(mode==1)a=2*(a/2)+(*this)(2);
           if(mode==2)a=(*this)(12);
           if((*this)(3)!=0)break;
        }
        return d;
    }
};
struct Fit{Gate d;long long cost;uint64_t tie;};
double score(const Gate& d,int q){
    // prune based on accumulated nonnegative query costs only? No pruning.
    double mass[2][6]={{1}},age[2][6]={},total=0,probes=0;
    for(int t=0;t<256;t++){
        int i=t%2,k=1-i;
        fill(mass[k],mass[k]+6,0.);fill(age[k],age[k]+6,0.);
        for(int s=0;s<6;s++)if(mass[i][s]){
            double p=.5*mass[i][s],a=p+.5*age[i][s];
            for(int j=0;j<2;j++){
               int x=d[2*s+j],v=x/2;
               mass[k][v]+=p;
               if(x%2)probes+=p;
               else {age[k][v]+=a;total+=a;}
            }
        }
        // if no mass reachable outside closed blind components, loop remains exact
    }
    return .2*probes+q*total/25600;
}
bool cmp(const Fit& a,const Fit& b){return a.cost!=b.cost?a.cost<b.cost:a.tie>b.tie;}
string run(uint64_t seed,int q,int id){
    ostringstream out;
    Rng init{mt19937_64(seed)},e{mt19937_64(seed+1)},r{mt19937_64(seed+2)};
    auto make=[&](Rng& rng,Gate d){return Fit{d,llround(score(d,q)*1e10),rng.eng()};};
    array<Fit,128> pop{};
    for(int j=0;j<64;j++)pop[j]=make(init,init.fresh());
    sort(pop.begin(),pop.begin()+64,cmp);
    Fit best=pop[0];
    auto write=[&](string method,int gen,Fit a){
        out<<id<<","<<q<<","<<method<<","<<gen<<","<<seed<<","<<a.cost<<",";
        for(int v:a.d)out<<hex<<v<<dec;
        out<<"\n";
    };
    write("start",0,best);
    for(int gen=1;gen<=120;gen++){
        for(int j=64;j<128;j++){
            auto d=pop[e(8)].d;
            pop[j]=make(e,e.child(d));
            auto a=make(r,r.fresh());
            if(cmp(a,best))best=a;
        }
        for(int j=0;j<64;j++)pop[j].tie=e.eng();
        sort(pop.begin(),pop.end(),cmp);
        if(gen==1 || gen%20==0){write("evo",gen,pop[0]);write("random",gen,best);}
    }
    return out.str();
}
int main(int argc,char**argv){
    if(argc!=3)return 1;
    mt19937_64 master(stoull(argv[1]));int count=stoi(argv[2]);
    vector<uint64_t> seed(count);for(auto& x:seed)x=master();
    vector<string> rows(2*count);
    #pragma omp parallel for schedule(dynamic)
    for(int j=0;j<2*count;j++)rows[j]=run(seed[j%count],j/count,j%count);
    cout<<"rep,q,method,generation,seed,cost1e10,gate\n";
    for(auto& row:rows)cout<<row;
}

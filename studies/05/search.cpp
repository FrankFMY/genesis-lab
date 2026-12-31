#include "world.h"
#include <fstream>
#include <vector>
#include <sstream>
struct Random{
    mt19937_64 eng;
    int operator()(int z){uint64_t top=UINT64_MAX-UINT64_MAX%z,k;do{k=eng();}while(k>=top);return int(k%z);}
    DNA fresh(int n){
        DNA d{};
        for(int i=0;i<n;i++)d[i]={(*this)(6),(*this)(n),(*this)(n)};
        return d;
    }
    DNA child(DNA d,int n){
        for(int j=0;j<10;j++){
            int i=(*this)(n),k=(*this)(3);
            if(!k)d[i].m=(*this)(6);
            else (k==1?d[i].a:d[i].b)=(*this)(n);
            if((*this)(3)!=0)break;
        }
        return d;
    }
};
bool better(const Item& a,const Item& b){return a.fitness!=b.fitness?a.fitness>b.fitness:a.tie>b.tie;}
string run(uint64_t seed,int n,int p,int id){
    ostringstream out;
    Random init{mt19937_64(seed)},e{mt19937_64(seed+1)},r{mt19937_64(seed+2)};
    auto make=[&](Random& rng,DNA d){return Item{d,llround(value(d,n,p)*1e8),rng.eng()};};
    array<Item,128> pop{};
    for(int j=0;j<64;j++)pop[j]=make(init,init.fresh(n));
    sort(pop.begin(),pop.begin()+64,better);
    Item best=pop[0];
    auto write=[&](string method,int gen,Item a){
        out<<id<<","<<n<<","<<p<<","<<method<<","<<gen<<","<<seed<<","<<a.fitness<<",";
        for(int i=0;i<n;i++){auto g=a.d[i];out<<hex<<g.m<<g.a<<g.b<<dec;}out<<"\n";
    };
    write("start",0,best);
    for(int gen=1;gen<=120;gen++){
        for(int j=64;j<128;j++){
            auto d=pop[e(8)].d;
            pop[j]=make(e,e.child(d,n));
            auto a=make(r,r.fresh(n));
            if(better(a,best))best=a;
        }
        // fresh random tie breakers inside the pool
        for(int j=0;j<64;j++)pop[j].tie=e.eng();
        sort(pop.begin(),pop.end(),better);
        if(gen==1 || gen%20==0){write("evo",gen,pop[0]);write("random",gen,best);}
    }
    return out.str();
}
int main(int argc,char**argv){
    if(argc!=3)return 1;
    mt19937_64 master(stoull(argv[1]));int count=stoi(argv[2]);
    vector<uint64_t> seed(20*count);for(auto& x:seed)x=master();
    vector<string> rows(seed.size());
    #pragma omp parallel for schedule(dynamic)
    for(int j=0;j<(int)rows.size();j++){
        int n=array<int,5>{5,6,8,9,12}[(j/count)%5],p=array<int,4>{0,5,12,50}[j/(5*count)];
        rows[j]=run(seed[j],n,p,j%count);
    }
    cout<<"rep,S,p,method,generation,seed,fitness1e8,dna\n";
    for(auto& row:rows)cout<<row;
}

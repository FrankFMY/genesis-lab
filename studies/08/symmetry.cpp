#include <bits/stdc++.h>
#include <omp.h>
using namespace std;
#include "check.h"
// First 24 laws. One block of five letters has an exact image on every initial state.
struct Fast{unsigned char dest[32];uint32_t bad;};
Fast db[24][3125];
void populate(){
 for(int j=0;j<24;j++)for(int k=0;k<3125;k++)for(int x=0;x<32;x++){
    int z=x;
    for(int u=0,v=k;u<5;u++,v/=5)z=tv[j].dest[v%5][z];
    db[j][k].dest[x]=z;
    if(z)db[j][k].bad|=1u<<x;
 }
}
vector<string> todo;
struct Stats{
 uint64_t cand=0,all5=0,pass=0,by24=0,unresolved=0;
 int hard=-1,trial=0,final=0;
 string ex,first;
 void merge(const Stats&s){
   cand+=s.cand;all5+=s.all5;pass+=s.pass;by24+=s.by24;unresolved+=s.unresolved;
   if(!s.first.empty()&&(first.empty()||first>s.first))first=s.first;
   if(hard<s.hard||(hard==s.hard&&ex>s.ex)){
     hard=s.hard;trial=s.trial;final=s.final;ex=s.ex;
   }
 }
};
using P=array<int,5>;
struct Mode{P p;int center,kind;};
vector<Mode> opts[2][5];
string toword(int*w,int l){string s;for(int u=0;u<l;u++)s+=char('A'+w[u]);return s;}
inline int key(int*w){return w[0]+5*(w[1]+5*(w[2]+5*(w[3]+5*w[4])));}
inline void trial(int*w,int l,Stats&r){
  const int c0=key(w),c1=key(w+5),c2=key(w+10),c3=key(w+15),c4=key(w+20),c5=key(w+25);
  for(int j=0;j<24;j++){
    const auto *b=db[j];
    unsigned bad=b[c5].bad;
    // At length 29 the last letter is repeated. Consecutive repeats are idempotent.
    for(int x=2;x<32;x+=2){
       int z=b[c3].dest[b[c2].dest[b[c1].dest[b[c0].dest[x]]]];
       if(((bad>>b[c4].dest[z])&1)){r.by24++;return;}
    }
  }
  r.pass++;
  for(int j=24;j<int(tv.size());j++){
    for(int x=1;x<32;x++){
       int z=x;for(int u=0;u<l&&z;u++)z=tv[j].dest[w[u]][z];
       if(z){
          if(j>=r.hard){if(j==r.hard&&r.ex<=toword(w,l))return;r.hard=j;r.trial=x;r.final=z;r.ex=toword(w,l);}
          return;
       }
    }
  }
  r.unresolved++;
  #pragma omp critical
  {todo.push_back(toword(w,l));}
  if(r.first.empty() || toword(w,l)<r.first)r.first=toword(w,l);
}
void gen(int l,int used,int*w,int d,Stats*stat){
   int h=l/2;
   if(d<h){
       for(int i=0;i<min(used+1,5);i++)if(!d||i!=w[d-1]){
          w[d]=i;gen(l,max(used,i+1),w,d+1,stat);
       }
       return;
   }
   for(auto&o:opts[l%2][w[h-1]]){
      // Only the first half is canonicalized.
      // Checking this additional symmetry is optional for soundness. We keep all placements.
      Stats &r=stat[o.kind];r.cand++;
      int mask=(1<<used)-1;
      if(l%2){w[h]=o.center;mask|=1<<o.center;}
      for(int i=0;i<used;i++)mask|=1<<o.p[i];
      if(mask!=31)continue;
      r.all5++;
      for(int u=0;u<h;u++)w[l-1-u]=o.p[w[u]];
      if(l==29)w[29]=w[28];
      trial(w,l,r);
   }
}
int main(){
 prepare();populate();
 P p{0,1,2,3,4};
 do{
   bool ok=true;int moved=0;
   for(int i=0;i<5;i++){if(p[p[i]]!=i)ok=false;moved+=p[i]!=i;}
   if(!ok)continue;
   for(int a=0;a<5;a++){
      if(a!=p[a])opts[0][a].push_back({p,-1,moved/2});
      for(int c=0;c<5;c++)if(c!=a&&c==p[c])opts[1][a].push_back({p,c,moved/2});
   }
 }while(next_permutation(p.begin(),p.end()));
 ofstream f("symmetry.csv");f<<"length,swaps,generated,all5,excluded24,after24,unresolved,example,start,end,F0,F1,F2,F3,F4,unresolved_example\n";
 for(int l:{29,30}){
  Stats total[3];double start=omp_get_wtime();
  #pragma omp parallel
  {
    Stats stats[3];int w[30]={};w[1]=1;
    #pragma omp for schedule(dynamic)
    for(int j=0;j<125;j++){
       int k=2;bool ok=true;
       for(int a=2,v=j;a<5;a++,v/=5){
          int i=v%5;
          if(i>k||i==w[a-1]){ok=false;break;}
          w[a]=i;k=max(k,i+1);
       }
       if(ok)gen(l,k,w,5,stats);
    }
    #pragma omp critical
    {for(int i=0;i<3;i++)total[i].merge(stats[i]);}
  }
  for(int i=0;i<3;i++){
     auto&r=total[i];if(!r.cand)continue;
     assert(r.by24+r.pass==r.all5);
     f<<l<<","<<i<<","<<r.cand<<","<<r.all5<<","<<r.by24<<","<<r.pass<<","<<r.unresolved<<","<<r.ex<<","<<r.trial<<","<<r.final;
     if(r.hard>=0){for(auto x:laws[r.hard])f<<","<<x;}else f<<",,,,,";
     f<<","<<r.first<<endl;
     cerr<<l<<" "<<i<<" "<<r.all5<<" "<<r.pass<<" "<<r.unresolved<<" "<<r.first<<" time "<<omp_get_wtime()-start<<endl;
  }
 }

 sort(todo.begin(),todo.end());
 ofstream u("remaining.txt");for(auto&w:todo)u<<w<<"\n";
}

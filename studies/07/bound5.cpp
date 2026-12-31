#include "walk.h"
#include <omp.h>
// A DFA state encodes a set of surviving starts on the 14 four-coordinate cycles.
struct Node{int edge[4];int d=100,z=0;};
vector<Node> a;
int fin=-1;
// Before the first occurrence of switch i, either face law may produce
// the current nonzero state. Restart it on each compatible cycle in the
// second face. We retain only singletons and consecutive pairs.
State expand(const State&s){
  bool one[4]={},two[4][4]={};
  for(int i=0;i<4;i++){
    one[i]=s.a[i]&~s.b[i];
    for(int j=0;j<4;j++)if(s.b[i]&to[i][j])two[i][j]=two[j][i]=true;
  }
  State t{};
  for(int i=0;i<4;i++){
     if(one[i])t.a[i]=beginS.a[i];
     for(int j=0;j<4;j++)if(two[i][j])t.b[i]|=to[i][j];
     t.a[i]|=t.b[i];
  }
  return t;
}
void build(){
  setup(4);for(int i=0;i<4;i++)beginS.b[i]=beginS.a[i];
  unordered_map<State,int,Hash> seen;
  vector<State> bag;
  auto add=[&](State s){
     auto p=seen.emplace(s,bag.size());
     if(p.second){bag.push_back(s);a.push_back(Node{});}
     return p.first->second;
  };
  add(beginS);
  int end=0;
  for(int k=0;k<int(bag.size());k++){
    State s=bag[k];if(s.empty()){fin=k;a[k].d=0;}
    for(int i=0;i<4;i++){
      int j=add(nextS(s,i));a[k].edge[i]=j;
    }
  }
  end=bag.size();
  for(int k=0;k<end;k++){int j=add(expand(bag[k]));a[k].z=j;}
  for(int k=end;k<int(bag.size());k++){
    State s=bag[k];
    for(int i=0;i<4;i++){int j=add(nextS(s,i));a[k].edge[i]=j;}
    if(bag.size()>9000000)abort();
  }
  for(int z=0;z<20;z++)for(int k=bag.size()-1;k>=0;k--)for(int i=0;i<4;i++)a[k].d=min(a[k].d,1+a[a[k].edge[i]].d);
  cerr<<"states "<<bag.size()<<" base "<<end<<" fin "<<fin<<" d "<<a[0].d<<endl;
  // Certify the distance labels with the local Bellman equalities.
  for(int k=0;k<(int)a.size();k++){
     int best=100;
     for(int i=0;i<4;i++)best=min(best,1+a[a[k].edge[i]].d);
     assert(a[k].d==(k==fin?0:best));
     assert(a[k].d<=15);if(k<end)assert(a[a[k].z].d>=a[k].d);
  }
}
// x: pre-switch and interior obligations. y: post-first obligations.
// open: coordinates still requiring a closing update. m: labels introduced.
struct St{
 int x[5]{},y[5]{},open=31,m=0,last=5;
};
char word[33]{};
unsigned long long counts[32],pass;
#pragma omp threadprivate(word,counts,pass)
inline bool go(St&s,int c,int r){
 int sum=0,o=s.open;
 s.last=c;
 if(c==s.m){s.m++;s.x[c]=a[s.x[c]].z;}
 if(s.x[c]==fin)o&=~(1<<c);
 s.open=o;int K=__builtin_popcount(o);
 if(r<K)return false;
 int md=100,required=0;unsigned hist=0,dead=0;
 for(int i=0;i<5;i++){
   if(i!=c){
     int l=c-(c>i);
     s.x[i]=a[s.x[i]].edge[l];if(i<s.m)s.y[i]=a[s.y[i]].edge[l];
   }
   int d=a[s.x[i]].d;
   int t=max(d,a[s.y[i]].d);
   sum+=t;
   int need=t+((o>>i)&1);
   if(need>r)return false;
   if((o>>i)&1){
     md=min(md,d);required+=d;
     hist+=1u<<(3*min(4,t-d));dead+=1u<<(3*min(5,r-d));
   }
 }
 // Each remaining letter is counted in exactly four projections.
 if(sum>4*r||(K&&md+K>r))return false;
 if(K>1){
   if(required+K*(K-1)/2>4*r)return false;
   // At most j letters can have their last update in the final j slots.
   // At least K-j letters need j units after their last update.
   // Only slots already charged to y can absorb this at no extra cost.
   int count=0,free=K;
   for(int j=1;j<K;j++){
      count+=(dead>>(3*j))&7; if(count>j)return false;
      free-=(hist>>(3*j-3))&7;
      sum+=max(0,K-j-free);
   }
 }
 return sum<=4*r;
}
#include "check.h"
int block;
#pragma omp threadprivate(block)
int L;
void dfs(St s,int r){
  counts[r]++;
  if(!r){pass++;check(block,word,L);return;}
  for(int i=0;i<min(s.m+1,5);i++){
    if(i==s.last)continue;
    auto t=s;
    if(go(t,i,r-1)){word[L-r]='A'+i;dfs(t,r-1);}
  }
}
vector<pair<string,St>> todo;
void split(St s,string p,int r){
 if(p.size()==8){todo.emplace_back(p,s);return;}
 for(int i=0;i<min(s.m+1,5);i++){
   if(i==s.last)continue;
   auto t=s;if(go(t,i,r-1))split(t,p+char('A'+i),r-1);
 }
}
int main(int argc,char**argv){
 if(argc!=2 || (atoi(argv[1])!=27 && atoi(argv[1])!=28)){
    cerr<<"choose a complete run at 27 or 28"<<endl;return 2;
 }
 prepare();build();L=atoi(argv[1]);split({},"",L);int qty=todo.size();
 summary.resize(qty);cerr<<"N "<<todo.size()<<" checking "<<qty<<endl;
 unsigned long long C[32]{},P=0;
 double t=omp_get_wtime();
 #pragma omp parallel
 {
 #pragma omp for schedule(dynamic)
 for(int i=0;i<qty;i++){
   block=i;auto&[p,s]=todo[i];memcpy(word,p.data(),8);dfs(s,L-8);
 }
 #pragma omp critical
 { P+=pass;for(int z=L-8;z>=0;z--)C[z]+=counts[z]; }
 }
 for(int z=L-8;z>=0;z--)cout<<L-z<<" "<<C[z]<<endl;
 cout<<"P "<<P<<endl;
 cerr<<"seconds "<<omp_get_wtime()-t<<endl;
 ofstream out("checks"+to_string(L)+".csv");out<<"prefix,through,first24,first500,left,word,F0,F1,F2,F3,F4,start,end,unresolved\n";
 unsigned long long M=0,H=0,A=0;
 for(int i=0;i<qty;i++){
   auto&r=summary[i];M+=r.miss;H+=r.first24;A+=r.first500;
   out<<todo[i].first<<","<<r.pass<<","<<r.first24<<","<<r.first500<<","<<r.miss<<","<<r.witness;
   if(r.id>=0){for(int u:laws[r.id])out<<","<<u;out<<","<<r.start<<","<<r.left;}
   else out<<",,,,,,,";
   out<<","<<r.other<<"\n";
 }
 cout<<"first24 "<<H<<" first500 "<<A<<" unresolved "<<M<<endl;
 if(M!=0)return 1;
}

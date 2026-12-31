#include <bits/stdc++.h>
using namespace std;
// Independent all-pairs check for n=3. Each of the 12 edges has nine
// observed bits. Build an inverse table by solving for affine functions,
// then assemble observations from machine states for all switch vectors.
int main(){
 string w="124703562471356047125603712460352471";
 vector<array<int,3>> edges;
 for(int x=0;x<8;x++)for(int i=0;i<3;i++)if(!(x>>i&1))edges.push_back({x,x^(1<<i),i});
 vector<int> laws;
 for(int a=0;a<4096;a++){
    int f[8]={};
    for(int k=0;k<12;k++)if((a>>k)&1){
        auto[x,y,i]=edges[k];f[x]|=1<<i;f[y]|=1<<i;
    }
    bool ok=true;
    for(int j=0;j<8;j++)for(int i=0;i<j;i++)if(!((i^j)&~(f[i]^f[j])))ok=false;
    if(ok)laws.push_back(a);
 }
 assert(laws.size()==744);
 unsigned short inv[12][512]{};
 for(int k=0;k<12;k++){
   auto[a,b,i]=edges[k];
   bitset<512> seen;
   for(int f=0;f<512;f++){
      int p=256,z=0;
      for(char c:w){
        int x=c-'0';
        if(x==a||x==b)z=z*2+__builtin_parity(p&f);
        p^=1<<x;
      }
      inv[k][z]=f;seen[z]=1;
   }
   assert(seen.all());
 }
 long long total=0,memory=0;
 for(int s=0;s<256;s++){
    int obs[12]={},state=0;
    for(char c:w){
       int x=c-'0';
       for(int k=0;k<12;k++)if(x==edges[k][0]||x==edges[k][1])obs[k]=obs[k]*2+state;
       state^=(s>>x)&1;
    }
    for(int a:laws)for(int b:laws){
       int A=0,B=0,S=0;
       for(int k=0;k<12;k++){
          int z=(obs[k]&-((b>>k)&1))|((511^obs[k])&-((a>>k)&1));
          int code=inv[k][z],bit=code>>8,r=code&255;
          if(r&&S&&S!=r)return 2;
          S|=r;A|=bit<<k;B|=(bit^bool(r))<<k;
       }
       if(A!=a||B!=(s?b:a)||S!=(a==b?0:s))return 1;
       total++;memory+=S!=0;
    }
 }
 cout<<"valid_tables "<<laws.size()<<"\ninput_triples "<<total<<"\nobservable_memory "<<memory<<"\nstatic_behaviour "<<total-memory<<"\nerrors 0\n";
}

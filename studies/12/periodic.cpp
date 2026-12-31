#include <bits/stdc++.h>
using namespace std;
int main(){
 int T[64][64]={};
 for(int z=0;z<64;z++)for(int x=0;x<64;x++)for(int j=0;j<6;j++){
   int i=(x>>((j+5)%6)&1)*8+(x>>j&1)*4+(x>>((j+1)%6)&1)*2+(z>>j&1);
   T[z][x]|=(5476>>i&1)<<j;
 }
 ofstream fo("results/periodic.csv");fo<<"target,first,second,rest1,rest2,p01,p05,p10,p25\n";fo<<setprecision(16);
 for(int target:{3,27}){
   vector<string> tables(4096);
   #pragma omp parallel for schedule(dynamic)
   for(int h=0;h<4096;h++){
      int z[2]={h>>6,h&63};ostringstream out;out<<setprecision(13);
      int r1=T[z[0]][target];out<<target<<","<<z[0]<<","<<z[1]<<","<<r1<<","<<T[z[1]][r1];
      for(double p:{0.01,0.05,0.1,0.25}){
         array<double,256> a={},b={};a[target]=1;
         for(int t=0;t<256;t++){
           b.fill(0);auto &s=T[z[t%2]];
           for(int i=0;i<256;i++)if(a[i]){
             for(int j=0;j<=6;j++){
                int x=s[(i&63)^(j==6?0:1<<j)];
                int v=x==target?x:x+64*(1+(i>>6));
                if(v<256)b[v]+=a[i]*(j<6?p/6:1-p);
             }
           }
           a=b;
         }
         out<<","<<accumulate(a.begin(),a.end(),0.);
      }
      out<<"\n";tables[h]=out.str();
   }
   for(auto&s:tables)fo<<s;
 }
}

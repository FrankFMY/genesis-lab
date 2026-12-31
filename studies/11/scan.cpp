#include <bits/stdc++.h>
using namespace std;
constexpr int N=12,M=1<<N;
int idx(int j){return (j+N)%N;}
int step(int x,int f){
 int z=0;
 for(int j=0;j<N;j++){
  int k=4*((x>>idx(j-1))&1)+2*((x>>j)&1)+((x>>idx(j+1))&1);
  z|=((f>>k)&1)<<j;
 }
 return z;
}
int main(){
 vector<string> tables(256);
 #pragma omp parallel for schedule(dynamic)
 for(int f=0;f<256;f++){
  int F[M],weights[M]={};int pred[5][M];
  for(int x=0;x<M;x++)F[x]=step(x,f);
  for(int x=0;x<M;x++){
   int z=x;
   for(int t=0;t<32;t++)z=F[z];
   weights[z]++;
   z=x;
   for(int l=1;l<=4;l++){z=F[z];pred[l][x]=z&1;}
  }
  ostringstream out;
  for(int r=1;r<=4;r++){
   int a=1<<idx(-r),b=1<<idx(r),ports=a|b;
   // For each path with fixed a,b, compute the allowed pair of answers at all delays.
   int cnt[2][5][7][2]={};
   for(int x=0;x<M;x++)if(!(x&ports)){
    int w=weights[x]+weights[x|a]+weights[x|b]+weights[x|a|b];
    int p[4]={x,x|b,x|a,x|a|b};
    // Lookup set at t=8; all 8..15; all t≥8 using orbit proof for each path.
    for(int t=0;t<8;t++)for(int&z:p)z=F[z];
    for(int l=1;l<=4;l++)for(int k=0;k<2;k++){
     int n=0,v[4]={p[0],p[1],p[2],p[3]};
     for(;n<16;n++){
      bool ok=true;
      for(int ab=0;ab<4&&ok;ab++){
       int aa=ab>>1,bb=ab&1,z=v[ab]&~1;
       if(pred[l][z]!=(k?(aa^bb):aa)||pred[l][z|1]!=(k?(aa^bb^1):bb))ok=false;
       v[ab]=F[v[ab]];
      }
      if(!ok)break;
     }
     if(n>=16){
      int len=M;
      for(int ab=0;ab<4;ab++){
       int aa=ab>>1,bb=ab&1,z=v[ab];
       for(int t=16;t<len;t++){
        if(pred[l][z&~1]!=(k?(aa^bb):aa)||pred[l][z|1]!=(k?(aa^bb^1):bb)){len=t;break;}
        z=F[z];
       }
      }
      n=len;
     }
     int thresholds[]={1,2,3,4,8,16,M};
     for(int d=0;d<7;d++)if(n>=thresholds[d]){
      cnt[k][l][d][0]+=4;cnt[k][l][d][1]+=w;
     }
    }
   }
   for(int l=1;l<=4;l++)for(int k=0;k<2;k++){
    out<<f<<","<<r<<","<<l<<","<<k;
    for(int d=0;d<7;d++)for(int w=0;w<2;w++)out<<","<<cnt[k][l][d][w];
    out<<"\n";
   }
  }
  tables[f]=out.str();
 }
 ofstream fo("results/scan.csv");
 fo<<"rule,r,l,task";
 for(string s:{"1","2","3","4","8","16","ever"})fo<<",cold"<<s<<",warm"<<s;
 fo<<"\n";
 for(auto&s:tables)fo<<s;
}

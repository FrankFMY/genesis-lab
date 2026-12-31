#include <bits/stdc++.h>
using namespace std;
constexpr int n=12,m=1<<n;
int setb(int x,int j,int b){int k=(j+n)%n;return (x&~(1<<k))|(b<<k);}
int main(){
 vector<string> tables(256);
 #pragma omp parallel for schedule(dynamic)
 for(int f=0;f<256;f++){
  int F[m],P[33][m],raw[5][m],W[m]={}; bool forever[5][m];
  for(int x=0;x<m;x++){
   P[0][x]=x;F[x]=0;
   for(int i=0;i<n;i++){
    int code=0;
    for(int j=-1;j<2;j++)code=code*2+((x>>((i+j+n)%n))&1);
    F[x]|=((f>>code)&1)<<i;
   }
  }
  for(int t=1;t<=32;t++)for(int x=0;x<m;x++)P[t][x]=F[P[t-1][x]];
  for(int x=0;x<m;x++)W[P[32][x]]++;
  for(int l=1;l<=4;l++){
   for(int x=0;x<m;x++){
     raw[l][x]=((P[l][x&~1]&1)<<1)|(P[l][x|1]&1);
     forever[l][x]=true;
   }
   bool changed=true;
   while(changed){
    changed=false;
    for(int x=0;x<m;x++)if(forever[l][x]&&(!forever[l][F[x]]||raw[l][F[x]]!=raw[l][x]))forever[l][x]=false,changed=true;
   }
  }
  ostringstream o;
  for(int s: {0,-2,-1,1,2})for(int tau=1;tau<=8;tau++){
    auto teach=[&](int x,int c,int v){return s?setb(setb(x,0,c),s,v):setb(x,c?2:-2,v);};
    int cnt[5][4]={};int first[5]={};
    for(int x=0;x<m;x++){
      int ok=15,longok=15;
      for(int c=0;c<2&&ok;c++)for(int a=0;a<2&&ok;a++){
        int y=P[tau][teach(x,c,a)];
        for(int b=0;b<2&&ok;b++){
          int z=P[8][teach(y,1-c,b)];
          for(int l=1;l<=4;l++)if(ok&(1<<(l-1))){
            if(raw[l][z]!=(c?2*b+a:2*a+b))ok&=~(1<<(l-1));
            if(!forever[l][z])longok&=~(1<<(l-1));
          }
        }
      }
      for(int l=1;l<=4;l++)if(ok&(1<<(l-1))){
        cnt[l][0]++;cnt[l][1]+=W[x];
        if(longok&(1<<(l-1))){
          cnt[l][2]++;cnt[l][3]+=W[x];if(W[x])first[l]=x;
        }
      }
    }
    for(int l=1;l<=4;l++)if(cnt[l][0]){
     o<<f<<","<<s<<","<<tau<<","<<l;
     for(int k:cnt[l])o<<","<<k;
     o<<","<<first[l]<<"\n";
    }
  }
  tables[f]=o.str();
 }
 ofstream fo("results/serial_nonzero.csv");
 fo<<"rule,port,tau,l,cold,warm,cold_forever,warm_forever,example\n";
 for(auto&s:tables)fo<<s;
}

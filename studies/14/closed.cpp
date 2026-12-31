#include <bits/stdc++.h>
using namespace std;
// One round of the selected clock. This version obtains the earlier closure by
// simulating ticks. It never uses an inferred order to advance the state.
int r[5],s[5],a[6]={0,0,0,1,1,2},b[6]={1,2,3,2,3,3};
int pw[]={1,5,25,125};
int trans[625][6][2],fired[625][6];
bool strict0[625],reversal[625][6][2];
int touch(int x,int phase){
  for(int j=0;j<10;j++)x=(j==phase+1?s:r)[x];
  return x;
}
int main(int argc,char**argv){
 if(argc!=3)return 1;
 for(int i=0;i<5;i++){r[i]=argv[1][i]-48;s[i]=argv[2][i]-48;}
 for(int x=0;x<625;x++){
   int h[4],t[4],z=0;
   for(int i=0;i<4;i++){h[i]=(x/pw[i])%5;z|=1<<h[i];int u=h[i];for(int j=0;j<5;j++){if(!u)t[i]=j;u=r[u];}assert(u==h[i]);}
   strict0[x]=__builtin_popcount(z)==4;
   for(int k=0;k<6;k++){
     int i=a[k],j=b[k],w=t[i]==t[j]?-1:(t[i]<t[j]?i:j);
     fired[x][k]=w;
     for(int d=0;d<2;d++){
       int u=w<0?0:touch(h[w],d);
       trans[x][k][d]=w<0?x:x+pw[w]*(u-h[w]);
       int time=0;while(u){u=r[u];time++;}
       bool rev=w>=0&&strict0[x];
       for(int l=0;l<4&&rev;l++)if(w!=l)rev=t[w]<t[l]&&time>t[l];
       reversal[x][k][d]=rev;
     }
   }
 }
 array<int,6> perm={0,1,2,3,4,5};
 ofstream out("results/closed.csv");
 out<<"order,mask,seed,tail,period,firstStrict,firstReversal,cycleStrict,cycleReversal,cycleFired,orders\n";
 int seen[3750]={},stamp[3750]={},index=0;
 do{
   string p;for(int e:perm)p+=char(e+48);
   for(int mask=0;mask<64;mask++)for(int seed=-1;seed<8;seed++){
     index++;
     int x=(seed<0?0:pw[seed%4]*touch(0,seed/4)),t=0,fs=-1,fr=-1;
     int ct=0,cr=0,cf=0;int ns[3751]={},nr[3751]={},nf[3751]={};
     int v=6*x;
     while(stamp[v]!=index){
       int j=t%6,d=mask>>j&1,k=perm[j];
       stamp[v]=index;seen[v]=t;
       ns[t]=ct;nr[t]=cr;nf[t]=cf;
       if(strict0[x]){ct++;if(fs<0)fs=t;}
       if(reversal[x][k][d]){cr++;if(fr<0)fr=t;}
       cf+=fired[x][k]!=-1;x=trans[x][k][d];t++;v=6*x+t%6;
     }
     int y=seen[v];
     out<<p<<','<<mask<<','<<seed<<','<<y<<','<<t-y<<','<<fs<<','<<fr<<','<<ct-ns[y]<<','<<cr-nr[y]<<','<<cf-nf[y]<<','<<ct<<'\n';
   }
 }while(next_permutation(perm.begin(),perm.end()));
}

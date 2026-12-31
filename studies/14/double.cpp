#include <bits/stdc++.h>
using namespace std;
// Exact deterministic pairs. Time to closing, contact and delays precomputed
// by running clocks. Independent check in coupled.py uses literal transitions.
const int N=625;
int R[5],S[5],a[6]={0,0,0,1,1,2},b[6]={1,2,3,2,3,3};
int pw[]={1,5,25,125},D[5],step0[N][4][2],choice[N][6];
bool ordered[N],falls[N][4][2];
int touch(int x,int phase){
  for(int j=0;j<10;j++)x=(j==phase+1?S:R)[x];
  return x;
}
int main(int argc,char**argv){
 if(argc!=3)return 1;
 for(int i=0;i<5;i++){R[i]=argv[1][i]-48;S[i]=argv[2][i]-48;}
 for(int i=0;i<5;i++){int j=i;while(j){D[i]++;j=R[j];}}
 for(int x=0;x<N;x++){
   int h[4],t[4],z=0;
   for(int i=0;i<4;i++){h[i]=(x/pw[i])%5;z|=1<<h[i];t[i]=D[h[i]];}
   ordered[x]=__builtin_popcount(z)==4;
   for(int k=0;k<6;k++){
     int i=a[k],j=b[k];choice[x][k]=t[i]==t[j]?-1:(t[i]<t[j]?i:j);
   }
   for(int w=0;w<4;w++)for(int d=0;d<2;d++){
       int u=touch(h[w],d);
       step0[x][w][d]=x+pw[w]*(u-h[w]);
       bool rev=ordered[x];
       for(int l=0;l<4&&rev;l++)if(w!=l)rev=t[w]<t[l]&&D[u]>t[l];
       falls[x][w][d]=rev;
   }
 }
 array<int,6> perm={0,1,2,3,4,5};
 ofstream out("results/coupled.csv");
 out<<"variant,order,mask,seed,tail,period,firstActor,firstOther,active,passive,activeLoop,passiveLoop,liveLoop,anyStrict,loopStrict\n";
 vector<int> seen(6*N*N),stamp(6*N*N);
 vector<array<int,4>> hist(6*N*N);int index=0;
 for(int link=0;link<3;link++)do{
   string p;for(int e:perm)p+=char(e+48);
   for(int mask=0;mask<64;mask++)for(int seed=-1;seed<8;seed++){
     index++;
     int x=(seed<0?0:pw[seed%4]*touch(0,seed/4)),y=0,t=0,fa=-1,fp=-1;
     int ca=0,cp=0,cf=0,ct=0;
     int v=6*(N*x+y);
     while(stamp[v]!=index){
       int j=t%6,d=mask>>j&1,k=perm[j];
       stamp[v]=index;seen[v]=t;hist[t]={ca,cp,cf,ct};
       // x always denotes the actor of THIS round. Next round reverses roles.
       if(ordered[x]||ordered[y])ct++;
       int w=choice[x][k];
       if(w>=0){
         cf++;
         if(falls[x][w][d]){ca++;if(fa<0)fa=t;}
         x=step0[x][w][d];
         if(link){
           int u=d^(link==2);
           if(falls[y][w][u]){cp++;if(fp<0)fp=t;}
           y=step0[y][w][u];
         }
       }
       swap(x,y);t++;v=6*(N*x+y)+t%6;
     }
     int z=seen[v];
     out<<link<<','<<p<<','<<mask<<','<<seed<<','<<z<<','<<t-z<<','<<fa<<','<<fp<<','<<ca<<','<<cp<<','<<ca-hist[z][0]<<','<<cp-hist[z][1]<<','<<cf-hist[z][2]<<','<<ct<<','<<ct-hist[z][3]<<'\n';
   }
 }while(next_permutation(perm.begin(),perm.end()));
}

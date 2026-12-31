// Target encoded directly as a single observed bit, with no error computation.
// Enumerating e=0,1 reorders the two labels, whose set is always {0,1}.
#include <bits/stdc++.h>
using namespace std;
constexpr int N=12,M=1<<N;
int main(){
 vector<string> tabs(256);
 #pragma omp parallel for schedule(dynamic)
 for(int f=0;f<256;f++){
   int F[M],P[33][M],W[M]={};
   for(int x=0;x<M;x++){
     F[x]=0;P[0][x]=x;
     for(int j=0;j<N;j++){
        int k=((x>>((j+N-1)%N)&1)*4+(x>>j&1)*2+(x>>((j+1)%N)&1));
        F[x]|=(f>>k&1)<<j;
     }
   }
   for(int t=1;t<=32;t++)for(int x=0;x<M;x++)P[t][x]=F[P[t-1][x]];
   for(int x=0;x<M;x++)W[P[32][x]]++;
   ostringstream out;
   for(int l=1;l<=4;l++)for(int o=(l?-2:0);o<=(l?2:0);o++){
     int r[M];bool quiet[M];
     for(int x=0;x<M;x++){
       int i=(o+N)%N;
       r[x]=l?((P[l][x&~1]>>i&1)*2+(P[l][x|1]>>i&1)):(x&1);
       quiet[x]=1;
     }
     bool change=true;
     while(change){
       change=false;
       for(int x=0;x<M;x++)if(quiet[x]&&(!quiet[F[x]]||r[x]!=r[F[x]]))quiet[x]=false,change=true;
     }
     for(int s=-5;s<=6;s++)for(int tau=0;tau<=6;tau++){
        if(!tau&&!s)continue;
        int dest[M][4];int k=1<<((s+N)%N);
        int nq=l?2:1;
        for(int x=0;x<M;x++)for(int q=0;q<nq;q++)for(int e=0;e<2;e++){
           int z=P[tau][(x&~1)|q];
           int label=e^((r[x]>>(1-q))&1);
           dest[x][2*q+e]=P[8][(z&~k)|(label*k)];
        }
        for(int t=(l?1:0);t<=(l?2:0);t++){
           bool alive[M]={};int cnt[8]={};
           for(int x=0;x<M;x++){
             if(t==1&&r[x]!=1&&r[x]!=2)continue;
             bool ok=true,longok=true;
             for(int q=0;q<nq&&ok;q++)for(int e=0;e<2;e++){
               int y=dest[x][2*q+e];
               int wanted=r[x]^(e*(t==1?3:(t==0?1:2-q)));
               if(r[y]!=wanted)ok=false;
               if(!quiet[y])longok=false;
             }
             if(ok){
               cnt[0]++;cnt[1]+=W[x];
               if(longok){
                 cnt[2]++;cnt[3]+=W[x];
                 alive[x]=quiet[x];
               }
             }
           }
           if(!cnt[0])continue;
           change=true;
           while(change){
             change=false;
             for(int x=0;x<M;x++)if(alive[x]){
               bool v=alive[F[x]];
               for(int i=0;i<2*nq;i++)v&=alive[dest[x][i]];
               if(!v)alive[x]=false,change=true;
             }
           }
           int ex=-1,mask=0;
           for(int x=0;x<M;x++)if(alive[x]){
             cnt[4]++;cnt[5]+=W[x];mask|=1<<r[x];if(ex<0&&W[x])ex=x;
           }
           out<<f<<","<<l<<","<<o<<","<<s<<","<<tau<<","<<t;
           for(int i=0;i<6;i++)out<<","<<cnt[i];
           out<<","<<mask<<","<<ex<<"\n";
        }
     }
   }
   tabs[f]=out.str();
 }
 ofstream fo("results/raw_nonzero.csv");
 fo<<"rule,l,o,s,tau,task,cold,warm,cold_forever,warm_forever,cold_repeat,warm_repeat,mask,example\n";
 for(auto&s:tabs)fo<<s;
}

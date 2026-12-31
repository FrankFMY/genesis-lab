/* Backwards finite-horizon value recursion using long double. */
#include <bits/stdc++.h>
using namespace std;
int update(int x,int y,int f){
 int z=0;
 for(int i=0;i<6;i++){
   int u=0;
   for(int a=-1;a<=1;a++)u=u*2+((x>>((i+a+6)%6))&1);
   z|=((f>>(2*u+(y>>i&1)))&1)<<i;
 }
 return z;
}
int main(){
 vector<string> table(2*2*4);
 #pragma omp parallel for schedule(dynamic)
 for(int k=0;k<16;k++){
   int s=k<8?3:27,z=k<8?60:36,m=k%8<4?6:12;int rate=(array<int,4>{1,5,10,25})[k%4];
   long double p=rate/100.L;
   ostringstream os;os<<setprecision(16);
   for(int mode=0;mode<5;mode++){
     int B=mode?64:4096;
     int a=mode==0?s|z<<6:s;
     int target=mode==1?z:mode==2?36:mode==3?44:52;
     if(mode&&(update(s,target,5476)!=s||(mode>1&&target==z)))continue;
     vector<int>T(B);
     for(int i=0;i<B;i++){
       int u=i&63,w=i>>6;
       T[i]=mode?update(u,target,5476):update(u,w,5476)+64*update(w,u,22901);
     }
     vector<long double>A(4*B,1),D(4*B),values(B);
     for(int h=1;h<=256;h++){
        for(int d=0;d<4;d++){
           for(int i=0;i<B;i++){
             int j=T[i];
             values[i]=(j&63)==s?A[j]:d==3?0:A[(d+1)*B+j];
           }
           for(int i=0;i<B;i++){
             long double sum=0;
             for(int j=0;j<m;j++)sum+=values[(i^(1<<j))&(B-1)];
             D[d*B+i]=values[i]*(1-p)+sum*(p/m);
           }
        }
        A.swap(D);
     }
     os<<(k<8?"A":"B")<<","<<m<<","<<rate<<","<<(mode?target:-1)<<","<<A[a]<<"\n";
   }
   table[k]=os.str();
 }
 ofstream fo("results/backward.csv");fo<<"home,exposed,pct,z,success\n";for(string& v:table)fo<<v;
}

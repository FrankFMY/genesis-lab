#include <bits/stdc++.h>
using namespace std;
int main(){
 int step[64][64]={};
 for(int z=0;z<64;z++)for(int x=0;x<64;x++)for(int j=0;j<6;j++){
   int i=(x>>((j+5)%6)&1)*8+(x>>j&1)*4+(x>>((j+1)%6)&1)*2+(z>>j&1);
   step[z][x]|=(5476>>i&1)<<j;
 }
 ofstream fo("results/words.csv");fo<<"target,missed_no_fault,failed_single,count\n";
 for(int target:{3,27}){
    long long counts[2][25]={};
    vector<vector<int>> survivors(64);
    #pragma omp parallel for reduction(+:counts[:2][:25])
    for(int a=0;a<64;a++)for(int b=0;b<64;b++)for(int c=0;c<64;c++)for(int d=0;d<64;d++){
       int z[4]={a,b,c,d};int faults=0,miss=1,x=target;
       for(int t=0;t<4;t++){
          for(int k=0;k<6;k++){
             int y=x^(1<<k);bool notseen=true;
             for(int u=t;u<4;u++){
                y=step[z[u]][y];if(y==target){notseen=false;break;}
             }
             faults+=notseen;
          }
          x=step[z[t]][x];if(x==target){miss=0;break;}
       }
       counts[miss][faults]++;
       if(!miss&&!faults)survivors[a].push_back(a|(b<<6)|(c<<12)|(d<<18));
    }
    for(int j=0;j<2;j++)for(int k=0;k<=24;k++)fo<<target<<","<<j<<","<<k<<","<<counts[j][k]<<"\n";
    cout<<target<<" all safe words "<<counts[0][0]<<"\n";
    if(counts[0][0]<=200000){
      ofstream out("results/safe"+to_string(target)+".csv");out<<"a,b,c,d,first\n";
      for(auto &v:survivors)for(int w:v){
         int x=target,t=0;
         do{x=step[w>>(6*t)&63][x];t++;}while(x!=target&&t<4);
         out<<(w&63)<<","<<(w>>6&63)<<","<<(w>>12&63)<<","<<(w>>18&63)<<","<<t<<"\n";
      }
    }
 }
}

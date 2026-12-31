#include <bits/stdc++.h>
using namespace std;
// A fixed state can output any one of the 64 tournaments. An oracle knows
// the whole true ordering before selecting a state but not the pair to be tested.
int dist0[64][24],best[7],opt[7][6],cur[6];
long long visited[7],equalbest[7];
void go(int t, int start, const int* left){
  for(int m=start;m<64;m++){
    int next[24],err=0;
    for(int j=0;j<24;j++){next[j]=min(left[j],dist0[m][j]);err+=next[j];}
    cur[t-1]=m;
    visited[t]++;
    if(err<best[t]){
      best[t]=err;equalbest[t]=0;
      for(int j=0;j<t;j++)opt[t][j]=cur[j];
    }
    if(err==best[t])equalbest[t]++;
    if(t<6)go(t+1,m+1,next);
  }
}
int main(){
 int p[]={0,1,2,3},n=0;
 do{
   int code=0,j=0;
   for(int a=0;a<4;a++)for(int b=a+1;b<4;b++)code|=(p[a]<p[b])<<(j++);
   for(int v=0;v<64;v++)dist0[v][n]=__builtin_popcount(v^code);
   n++;
 }while(next_permutation(p,p+4));
 int init[24];fill_n(init,24,7);fill_n(best,7,150);
 go(1,0,init);
 ofstream o("results/switch.csv");
 o<<"k,scanned,wrong,right,optimalSets,masks\n";
 for(int i=1;i<=6;i++){
   o<<i<<','<<visited[i]<<','<<best[i]<<','<<144-best[i]<<','<<equalbest[i]<<',';
   for(int j=0;j<i;j++)o<<(j?" ":"")<<opt[i][j];o<<'\n';
 }
}

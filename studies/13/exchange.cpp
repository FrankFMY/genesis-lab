#include <bits/stdc++.h>
using namespace std;
int main(){
 ofstream out("results/two.csv");out<<"policy,memory,G,h0,priority0,priority1,maxsteps\n";
 ofstream stat("results/two_stats.csv");stat<<"G,hold,all0,all1,both,max1,max2,max3,max4,max5,max6,max7,calibrated,priority\n";
 long long z[4][13]={};long long mult=0;
 for(int p=0;p<6561;p++){
   int a[8],x=p;
   for(int i=0;i<8;i++){a[i]=x%3;x/=3;}
   for(int g=0;g<4;g++)if(a[g]==0&&a[g+4]==0){
    auto&r=z[g];r[0]+=1024;
    bool duplicate=false;for(int u=0;u<4;u++)if(u!=g&&!a[u]&&!a[u+4])duplicate=true;
    if(duplicate)continue;
    for(int m=0;m<1024;m++){
      int steps[2]={},next[8];
      for(int w=0;w<2;w++){
       for(int s=0;s<8;s++){
         int cmd=a[s],e=cmd?(w?3-cmd:cmd):0;
         int key=5*(s>>2)+(cmd?2*(cmd-1)+e:0);
         next[s]=((s&3)^e)+4*((m>>key)&1);
       }
       for(int s=0;s<8;s++){
        int t=s,k=0;while((t&3)!=g&&k<8){t=next[t];k++;}
        steps[w]=max(k,steps[w]);if(k==8)break;
       }
       r[w+1]+=steps[w]<8;
      }
      int d=max(steps[0],steps[1]);
      if(d==8)continue;
      r[3]++;r[3+d]++;
      for(int h0=0;h0<2;h0++){
        bool ok=true;int pr[2]={};
        for(int w=0;w<2;w++){
          int h=h0^w;
          ok&=((m>>(5*h))&1)==h;
          for(int b:{1,2})ok&=a[(g^b)+4*h]==(w?3-b:b);
          int u=a[(g^3)+4*h];pr[w]=w?3-u:u;
          for(int b=0;b<2;b++)for(int q=0;q<4;q++)if(q!=g){
            int cmd=a[q+4*b];
            if(!cmd){ok=false;continue;}
            int e=w?3-cmd:cmd;
            ok&=((m>>(5*b+2*(cmd-1)+e))&1)==h;
          }
        }
        if(ok){
          r[11]++;r[12]+=pr[0]==pr[1];
          out<<p<<','<<m<<','<<g<<','<<h0<<','<<pr[0]<<','<<pr[1]<<','<<d<<'\n';
        }
      }
    }
   }
 }
 for(int g=0;g<4;g++){stat<<g;for(auto u:z[g])stat<<","<<u;stat<<"\n";}
}

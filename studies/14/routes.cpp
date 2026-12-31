#include <bits/stdc++.h>
using namespace std;
struct Stats{
    long long n=0,aff=0,chg=0,unch=0,stays=0,replace=0,back=0,sham=0,rewired=0,hidden=0,coincide=0;
};
int R[5],S[5];
int outcome(int x,int y){
    for(int k=0;k<5;k++){
       if((x==0)!=(y==0))return x==0?1:-1;
       x=R[x];y=R[y];
    }
    return 0;
}
using H=array<int,4>;
H touch(H h,int addr,int at){
    for(int i=1;i<=10;i++)for(int j=0;j<4;j++)h[j]=(i==at&&addr==j?S:R)[h[j]];
    return h;
}
H replay(H h,int addr,const string& seq){
    for(char c:seq){h=touch(h,addr,c=='p'?2:3);h=touch(h,addr,c=='p'?3:2);}
    return h;
}
int main(int argc,char**argv){
 if(argc!=3)return 1;
 int labels[5];
 for(int i=0;i<5;i++){R[i]=argv[1][i]-48;S[i]=argv[2][i]-48;}
 for(int j=0;j<5;j++){int t=0,x=j;while(x){t++;x=R[x];}labels[t]=j;}
 H q={0,1,2,3};vector<H> perms;do{perms.push_back(q);}while(next_permutation(q.begin(),q.end()));
 Stats total[24]={};
 for(int rank=0;rank<24;rank++){
   auto order=perms[rank];auto& r=total[rank];H before={};
   for(int j=0;j<4;j++)before[order[j]]=labels[j];
   int focus=order[0];
   H after=replay(before,focus,"ppppqpp"),matched=replay(before,focus,"pppqppp");
   H isolated=touch(before,focus,2),restored=touch(after,focus,2),unoffered=touch(before,-1,2);
   H patch=before;patch[focus]=after[focus];
   assert(before==matched&&after==isolated&&before==restored&&unoffered==before&&patch==after);
   for(auto b0:perms)for(auto b1:perms)for(auto common:perms){
      // Passive copies of two address banks, followed by a common downstream map.
      int top[8],last[4],moved[4];
      for(int j=0;j<4;j++){top[j]=b0[j];top[j+4]=b1[j];last[j]=common[j];moved[j]=last[j];}
      int other=order[3];
      for(int j=0;j<4;j++)if(last[j]==focus)moved[j]=other;else if(last[j]==other)moved[j]=focus;
      for(int i=0;i<8;i++)for(int j=0;j<8;j++)if(i!=j){
        int x=last[top[i]],y=last[top[j]];
        int u=outcome(before[x],before[y]),v=outcome(after[x],after[y]);
        if(x==y){r.coincide++;assert(!u&&!v);continue;}
        bool affected=x==focus||y==focus;
        r.n++;r.aff+=affected;r.chg+=v!=u;r.unch+=(!affected&&u==v);r.stays+=(affected&&u==v);
        r.sham+=outcome(matched[x],matched[y])==u;
        r.replace+=outcome(patch[x],patch[y])==v;
        r.back+=outcome(restored[x],restored[y])==u;
        int a=moved[top[i]],b=moved[top[j]];
        r.rewired+=outcome(before[a],before[b])==u;
        // A missing final observation gives a pair of indistinguishable worlds.
        // Old stored wiring gives the same answer in both. Swapping the two true
        // endpoints exchanges the correct response. One success out of two.
        r.hidden+=(u==outcome(before[x],before[y]))+(u==outcome(before[y],before[x]));
      }
   }
 }
 ofstream fo("results/routes.csv");fo<<"rank,order,n,affected,changed,unrelatedStable,affectedStable,patchCorrect,restoredCorrect,shamCorrect,rewiringStable,hiddenCorrect,ties\n";
 for(int i=0;i<24;i++){
   auto x=total[i];fo<<i<<',';for(auto u:perms[i])fo<<char(65+u);
   for(long long v:{x.n,x.aff,x.chg,x.unch,x.stays,x.replace,x.back,x.sham,x.rewired,x.hidden,x.coincide})fo<<','<<v;
   fo<<'\n';
 }
}

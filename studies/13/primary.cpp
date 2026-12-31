#include "world.h"
inline bool eq(X a,X b){return a.s==b.s&&a.z==b.z;}
inline int bit(U mask,int j){return (mask>>j)&1u;}
struct Track {X x[17];bool good;};
Track track(Engine &E,X T,U a,U b){
 Track tr;tr.x[0]={T.s^a,T.z^b};
 for(int h=1;h<=16;h++)tr.x[h]=E.go(tr.x[h-1]);
 tr.good=eq(T,tr.x[16]);return tr;
}
void run(int n,U seed,int nb,string name){
 vector<string> tables(nb);vector<array<long long,13>>stats(nb);
 #pragma omp parallel for schedule(dynamic)
 for(int batch=0;batch<nb;batch++){
  ostringstream log;auto &out=stats[batch];
  seed_seq seq{seed,U(batch)};mt19937 rng(seq);
  for(int trial=0;trial<10000;trial++){
   Engine E(n);E.f=rng()&65535;E.g=rng()&65535;
   X start={U(rng())&E.all,U(rng())&E.all},T=start;
   for(int i=0;i<16;i++)T=E.go(T);
   if(!T.s||!T.z||T.s==E.all||T.z==E.all||!eq(T,E.go(T)))continue;
   out[0]++;if(T.s==start.s||T.z==start.z)continue;
   out[1]++;Track s[16],z[16],idle=track(E,T,0,0);
   U vulnerable=0;
   for(int i=0;i<n;i++){
     s[i]=track(E,T,1u<<i,0);z[i]=track(E,T,0,1u<<i);
     X y=E.tape(T,T.z^(1u<<i),1u<<i);
     if(!eq(y,T))vulnerable|=1u<<i;
   }
   bool flags[7]={};
   for(int i=0;i<n;i++)if(s[i].good)for(int d=0;d<n;d++)if(i!=d&&z[d].good){
    Track both=track(E,T,1u<<i,1u<<d);
    if(!both.good)continue;
    flags[0]=1;const Track* tr[4]={&idle,&z[d],&s[i],&both};
    for(int t=1;t<=6;t++){
      X x[4];bool distinct=true;
      for(int k=0;k<4;k++){
        x[k]=tr[k]->x[t];
        for(int p=0;p<k;p++)if(eq(x[k],x[p]))distinct=false;
      }
      if(!distinct)continue; flags[1]=1;out[2]+=n-2;
      U mask=(x[0].z^x[1].z)&(x[0].z^x[2].z)&~(x[0].z^x[3].z)&~((1u<<i)|(1u<<d));
      for(U v=mask;v;v&=v-1){
        int j=__builtin_ctz(v);U a=1u<<j;
        flags[2]=1;out[3]++;
        if(!(a&vulnerable))continue;
        int cost=0,passed=0;
        for(int k=0;k<4;k++){
          X y=tr[k]->x[t+1];
          if(bit(y.s^T.s,j))cost|=1<<k;
          if(bit(E.eval(E.f,x[k].s,x[k].z^a)^y.s,j)==0)break;
          y.s^=a;
          for(int u=t+1;u<16;u++)y=E.go(y);
          if(eq(y,T))break;
          passed++;
        }
        if(passed<4)continue;
        flags[3]=1;out[4]++;
        if(cost){flags[4]=1;out[5]++;}
        if((cost&6)==6)flags[5]=1;
        if(t>=3&&cost)flags[6]=1;
        log<<batch<<','<<trial<<','<<n<<','<<E.f<<','<<E.g<<','<<start.s<<','<<start.z<<','<<T.s<<','<<T.z<<','<<i<<','<<d<<','<<j<<','<<t<<','<<cost<<'\n';
      }
    }
   }
   for(int k=0;k<7;k++)out[k+6]+=flags[k];
  }
  tables[batch]=log.str();
 }
 ofstream fo("results/"+name+".csv");fo<<"batch,trial,n,f,g,s0,z0,s,z,i,d,j,t,cost\n";for(auto &u:tables)fo<<u;
 ofstream out("results/"+name+"_stats.csv");
 out<<"seed,n,N,fixed,eligible,opportunities,xor_sites,strict_sites,cost_sites,recover,distinct,xor_worlds,strict_worlds,cost_worlds,both_cost,delayed_cost\n";
 out<<seed<<","<<n<<","<<10000*nb;
 cout<<name;
 for(int k=0;k<13;k++){long long total=0;for(auto&r:stats)total+=r[k];out<<','<<total;cout<<" "<<total;}out<<"\n";cout<<endl;
}
int main(int argc,char**argv){
 if(argc!=5)return 2;run(stoi(argv[1]),stoul(argv[2]),stoi(argv[3]),argv[4]);
}

#include "world.h"
int main(int argc,char**argv){
 if(argc!=4)return 1;
 U seed=stoul(argv[1]);int B=stoi(argv[2]);string name=argv[3];const int H=10000;
 vector<string> tables(B);vector<array<long long,14>> summary(B);
 #pragma omp parallel for schedule(dynamic)
 for(int k=0;k<B;k++){
   seed_seq seq{2504877978u,12u,seed,U(k)};mt19937 rng(seq);auto &A=summary[k];ostringstream log;
   for(int j=0;j<H;j++){
     Engine E(16); E.f=rng()&65535;E.g=rng()&65535;X x={U(rng())&65535u,U(rng())&65535u};
     if(E.shapes(x.s))continue;
     A[0]++;X T[64];T[0]=x;
     for(int i=1;i<=32;i++)T[i]=E.go(T[i-1]);
     U loc=E.shapes(T[32].s);
     for(int i=33;i<64&&loc;i++){
       T[i]=E.go(T[i-1]);U d=T[i].s^T[32].s;
       loc&=~(d|E.rol(d,-1)|E.rol(d,-2)|E.rol(d,-3)|E.rol(d,-4));
     }
     if(!loc)continue;
     A[1]++;bool good=false,rev=false;
     for(int p=0;p<16;p++)if(loc>>p&1){
       A[2]++;U mask=E.rol(31,p),a=0,b=0;
       U edge=0,active=0;
       for(int d:{0,4}){
          int neighbor=d==0?15:5;U outside=E.at(p+neighbor),u=E.at(p+d);
          U s=T[32].s;
          bool sensitive=true;
          for(U h:{s,s^outside})sensitive&=bool((E.eval(E.f,h,0)^E.eval(E.f,h,65535))&u);
          // Necessity of opposite commands. Both singleton input sets must differ.
          sensitive&=bool((E.eval(E.f,s,0)^E.eval(E.f,s^outside,0))&u);
          if(!sensitive)continue;
          edge|=u;
          for(int h=32;h<63;h++)if((s^T[h].s)&outside)active|=u;
       }
       if(!edge)continue;
       A[3]++;
       if(!active)continue;
       A[4]++;
       int best=0;
       U zwin=0,faults=0,nat=0,need=0;
       for(int i=0;i<20;i++){
          X y=T[32];
          if(i<9)y.s^=E.at(p+6+i);
          else y.z^=E.at(p+5+i-9);
          int mismatch=0;bool live=true;
          for(int h=0;h<15;h++){
             if(!mismatch&&((y.z^T[32+h].z)&active))mismatch=h+1;
             y=E.go(y);
             if((y.s^T[32].s)&mask){live=false;break;}
          }
          if(live)nat|=1u<<i;
          if(mismatch)need|=1u<<i;
          if(live&&mismatch)zwin|=1u<<i;
       }
       A[5]+=count(nat);A[6]+=count(need);A[7]+=count(zwin);A[8]+=count(zwin&511);
       A[9]+=!!zwin;A[10]+=!!(zwin&511);good|=!!zwin;rev|=!!(zwin&511);
       A[13]+=count(active)==2;
       log<<k<<","<<j<<","<<E.f<<","<<E.g<<","<<x.s<<","<<x.z<<","<<p<<","<<(E.rol(T[32].s,-p)&31)<<","<<E.rol(active,-p)<<","<<nat<<","<<need<<","<<zwin<<"\n";
     }
     A[11]+=good;A[12]+=rev;
   }
   tables[k]=log.str();
 }
 ofstream fo("results/"+name+".csv");fo<<"batch,trial,f,g,s,z,p,target,active,natural,different,win\n";
 for(auto&s:tables)fo<<s;
 ofstream out("results/"+name+"_stats.csv");
 out<<"stream,runs,eligible,formed_worlds,sites,gate,active,safe,mismatch,rescues,source_only,pass,pass_source,pass_worlds,pass_source_worlds,both_edges\n"<<seed<<","<<B*H;
 for(int i=0;i<14;i++){long long total=0;for(auto&r:summary)total+=r[i];out<<","<<total;}out<<"\n";
}

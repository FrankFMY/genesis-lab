#include "world.h"
int main(int argc,char**argv){
 if(argc!=4)return 1;
 U seed=stoul(argv[1]);int B=stoi(argv[2]);string name=argv[3];const int H=10000;
 vector<string> tables(B);vector<array<long long,14>> summary(B);
 #pragma omp parallel for schedule(dynamic)
 for(int k=0;k<B;k++){
   seed_seq seq{seed,U(k)};mt19937 rng(seq);auto &A=summary[k];ostringstream log;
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
       for(int t=0;t<3;t++)for(int l=0;l<5;l++){
          int t0=32+8*t;X v=T[t0];v.s^=E.at(p+l);X u=v;
          bool na=true,pl=true;
          for(int h=1;h<=15;h++){
            v=E.go(v);u=E.tape(u,T[t0+h-1].z,mask);
            if(h>=8){
             na&=!((v.s^T[t0].s)&mask);pl&=!((u.s^T[t0].s)&mask);
            }
          }
          a|=U(na)<<(5*t+l);b|=U(pl)<<(5*t+l);
       }
       A[3]+=count(a);A[4]+=count(b);A[5]+=a==32767;A[6]+=b==32767;
       A[7]+=count(a&~b);A[8]+=count(b&~a);
       auto pass=[](U a,U b){U m=32767^b;return a==32767&&count(m)>=3&&count((m|m>>5|m>>10)&31)>=2;};
       bool yes=pass(a,b),no=pass(b,a);good|=yes;rev|=no;
       A[9]+=yes;A[10]+=no;A[13]+=a==32767&&b==0;
       if(yes||no)log<<k<<","<<j<<","<<E.f<<","<<E.g<<","<<x.s<<","<<x.z<<","<<p<<","<<(E.rol(T[32].s,-p)&31)<<","<<a<<","<<b<<","<<(yes?1:-1)<<"\n";
     }
     A[11]+=good;A[12]+=rev;
   }
   tables[k]=log.str();
 }
 ofstream fo("results/"+name+".csv");fo<<"batch,trial,f,g,s,z,p,target,natural,tape,sign\n";
 for(auto&s:tables)fo<<s;
 ofstream out("results/"+name+"_stats.csv");
 out<<"seed,runs,eligible,formed_worlds,sites,ok,ok_tape,perfect,perfect_tape,rescues,harm,pass,reverse,pass_worlds,reverse_worlds,all_fail_tape\n"<<seed<<","<<B*H;
 for(int i=0;i<14;i++){long long total=0;for(auto&r:summary)total+=r[i];out<<","<<total;}out<<"\n";
}

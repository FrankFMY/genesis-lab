#include "world.h"
struct W{U s,z,m,v,b,c;};
int main(int argc,char**argv){
 if(argc!=4)return 1;
 int n=stoi(argv[1]),B=stoi(argv[3]),H=10000; U seed=stoul(argv[2]); Engine P(n);
 string key="results/D"+to_string(n);
 vector<W> cfg;
 U M=P.all;
 // One representative of each oriented orbit of potential fixed points.
 for(U s=1;s<M;s++)for(U z=0;z<=M;z++){
   bool unique=true;
   for(int i=1;i<n;i++)if(make_pair(P.rol(s,i),P.rol(z,i))<make_pair(s,z)){unique=false;break;}
   if(!unique)continue;
   auto tab=[&](U x,U y){
       U m=0,v=0;
       for(int i=0;i<n;i++){
         U j=(P.rol(x,1-i)&7u);
         j=((j&1)<<2)|(j&2)|((j>>2)&1);j=2*j+(y>>i&1);
         U mask=1u<<j;
         if((m&mask)&&bool(v&mask)!=bool(x>>i&1))return make_pair(0u,0u);
         m|=mask;if(x>>i&1)v|=mask;
       }
       return make_pair(m,v);
   };
   auto [m,v]=tab(s,z);auto [b,c]=tab(z,s); if(m&&b)cfg.push_back({s,z,m,v,b,c});
 }
 // For each law of S only iterate configurations still possible.
 vector<vector<W>> index(65536);
 for(auto w:cfg){
   U mask=w.m^65535;
   for(U free=mask;;free=(free-1)&mask){index[w.v|free].push_back(w);if(!free)break;}
 }
 vector<string> tables(B);vector<array<long long,7>> summary(B);
 #pragma omp parallel for schedule(dynamic)
 for(int batch=0;batch<B;batch++){
  seed_seq seq{seed,U(batch)};mt19937 rand(seq);ostringstream o;auto &A=summary[batch];
  for(int j=0;j<H;j++){
   Engine e(n,rand()&65535,0);e.g=rand()&65535;
   vector<X> good;
   for(auto w:index[e.f]){
     if((e.g&w.b)!=w.c)continue;
     X a={w.s,w.z};X y=e.go(a);assert(a.s==y.s&&a.z==y.z);
     bool ok=true;
     for(int i=0;i<n&&ok;i++){
       X x={w.s^(1u<<i),w.z};for(int t=0;t<8;t++)x=e.go(x);ok=x.s==a.s&&x.z==a.z;
     }
     if(ok)good.push_back(a);
   }
   if(good.empty())continue;A[0]++;if(good.size()<2)continue;A[1]++;
   int best=0;string row;
   for(auto a:good)for(auto v:good)if(count(a.s)<count(v.s))for(int l=0;l<n;l++){
     X b={e.rol(v.s,l),e.rol(v.z,l)};
     if(count(a.s^b.s)!=2)continue;
     int hard=0,miss=0;
     for(int i=0;i<n;i++)if((a.s^b.s)>>i&1){
       U s=a.s^(1u<<i);int m=0;
       for(X w:{a,b}){
         X x={s,w.z};
         for(int t=0;t<8;t++)x=e.tape(x,w.z,M);
         if(x.s!=w.s)m++;
       }
       hard+=m==2;miss+=m;
     }
     int rank=1+(miss>0)+(hard>0)+(hard>1);
     if(rank>best){
      best=rank;ostringstream r;
      r<<batch<<","<<j<<","<<e.f<<","<<e.g<<","<<a.s<<","<<a.z<<","<<b.s<<","<<b.z<<","<<hard<<","<<miss<<"\n";
      row=r.str();
     }
   }
   for(int q=1;q<=best;q++)A[1+q]++;
   if(best>=3) o<<row;
  }
  tables[batch]=o.str();
 }
 ofstream fo(key+".csv");fo<<"batch,trial,f,g,sa,za,sb,zb,hard,miss\n";for(auto&s:tables)fo<<s;
 ofstream out(key+"_stats.csv");out<<"n,seed,laws,one,two_classes,ambiguous,either_fail,both_fail,all_four\n"<<n<<","<<seed<<","<<B*H;
 for(int k=0;k<6;k++){long long total=0;for(auto&r:summary)total+=r[k];out<<","<<total;}out<<"\n";
}

#include "world.h"
struct W{U s,z,m,v,b,c;};
template<int N> struct Maps{
  unsigned char V[1<<N*2][N*2];
  U used[1<<N*2];
  static constexpr U M=(1<<N)-1;
  Maps(){
    for(U u=0;u<=M;u++)for(U v=0;v<=M;v++){
       U x=u|(v<<N);used[x]=0;
       for(int j=0;j<2*N;j++){
           U s=(j<N)?u:v,z=(j<N)?v:u;
           int i=(j%N),q=8*(s>>((i+N-1)%N)&1)+4*(s>>i&1)+2*(s>>((i+1)%N)&1)+(z>>i&1)+16*(j>=N);
           V[x][j]=q;used[x]|=1u<<q;
       }
    }
  }
  U step(U x,U laws)const{
     U y=0;
     for(int j=0;j<2*N;j++)y|=((laws>>V[x][j])&1)<<j;
     return y;
  }
  U projected(U x,U f)const{
     U y=x&~M;
     for(int j=0;j<N;j++)y|=((f>>V[x][j])&1)<<j;
     return y;
  }
  bool reaches(U start,U t,U law)const{
     U x=start;
     for(int j=0;j<8;j++){
       U y=step(x,law);if(y==t)return true;
       if(y==x||y==start)return false;
       x=y;
     }
     return false;
  }
};
template<int N> int run(int argc,char**argv){
 if(argc!=2)return 1;
 const int n=N;Engine P(n);
 string key="results/exact"+to_string(n);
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
 vector<vector<W>> grp(M+1);
 for(auto w:cfg)for(int l=0;l<n;l++){
   W v=w;v.s=P.rol(w.s,l);v.z=P.rol(w.z,l);
   if(l>0&&w.s==v.s&&w.z==v.z)break;
   grp[v.s].push_back(v);
 }
 Maps<N> lut;
 vector<string> tables(cfg.size());vector<array<long long,6>> stats(cfg.size());
 #pragma omp parallel for schedule(dynamic)
 for(size_t h=0;h<cfg.size();h++){
   auto x=cfg[h];auto &r=stats[h];ostringstream os;
   for(int a=0;a<n;a++)if(!(x.s>>a&1))for(int b=a+1;b<n;b++)if(!(x.s>>b&1))
   for(auto y:grp[x.s^(1u<<a)^(1u<<b)]){
     if(((x.v^y.v)&x.m&y.m)||((x.c^y.c)&x.b&y.b)||x.z==y.z)continue;
     U fm=(x.m|y.m)^65535,gm=(x.b|y.b)^65535;
     U ta=x.s|(x.z<<n),tb=y.s|(y.z<<n);
     r[0]++;r[1]+=1ll<<(count(fm)+count(gm));
     U p[2]={x.s^(1u<<a),x.s^(1u<<b)};
     for(U i=fm;;i=(i-1)&fm){
        U f=i|x.v|y.v;
        int hard=0;U req[4]={};
        for(int k=0;k<2;k++){
           bool pair=true;
           for(int w=0;w<2;w++){
              U t=w?tb:ta;
              U z=(t&~M)|p[k],need=0;
              for(int j=0;j<8;j++){
                need|=lut.used[z];
                z=lut.projected(z,f);
                if(z==t)break;
              }
              if(z==t)pair=false;
              else req[2*k+w]=need>>16;
           }
           hard+=pair;
        }
        if(hard){
          r[2]+=1ll<<count(gm);
          for(U j=gm;;j=(j-1)&gm){
            U g=j|x.c|y.c;U law=f|(g<<16);bool ok=true;
            // Each failed static replay must diverge from the closed trajectory before the last step.
            for(int d=0;d<4&&ok;d++)if(req[d]){
              U t=(d&1)?tb:ta;U z=(t&~M)|p[d/2];bool diverged=false;
              for(int k=0;k<7;k++){
                U u=lut.step(z,law);
                if((u^z)&~M){diverged=true;break;}
                if(u==z)break;
                z=u;
              }
              if(!diverged)ok=false;
            }
            if(ok){
              for(int d=0;d<4&&ok;d++){
                U t=(d&1)?tb:ta;
                ok=lut.reaches((t&~M)|p[d/2],t,law);
              }
              if(ok){
                 r[3]++;
                 for(int q=0;q<n&&ok;q++)if(q!=a&&q!=b){
                   ok=lut.reaches(ta^(1u<<q),ta,law)&&lut.reaches(tb^(1u<<q),tb,law);
                 }
                 if(ok){
                   r[4]++;r[5]+=hard==2;
                   os<<f<<","<<g<<","<<x.s<<","<<x.z<<","<<y.s<<","<<y.z<<","<<hard<<"\n";
                 }
              }
            }
            if(!j)break;
          }
        }
        if(!i)break;
     }
   }
   tables[h]=os.str();
 }
 ofstream fo(key+".csv");fo<<"f,g,sa,za,sb,zb,hard\n";for(auto&s:tables)fo<<s;
 ofstream out(key+"_stats.csv");out<<"n,classes,pairs,visits,eligible,shared,full,both\n"<<n<<","<<cfg.size();
 for(int k=0;k<6;k++){long long total=0;for(auto&r:stats)total+=r[k];out<<","<<total;}out<<"\n";return 0;
}
int main(int argc,char**argv){
 if(argc!=2)return 1;
 switch(atoi(argv[1])){case 4:return run<4>(argc,argv);case 5:return run<5>(argc,argv);case 6:return run<6>(argc,argv);case 7:return run<7>(argc,argv);default:return 1;}
}

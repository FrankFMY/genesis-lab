#include "world.h"
// Enumerate all (fixed background, law) pairs modulo a canonical choice of the background.
// Neither reduce the stabilizer nor use these counts as a frequency over laws.
struct Item { U home,known,ones; };
template<int N> struct Maps{
 static constexpr U K=1u<<N,M=K-1,H=K*K;
 array<array<unsigned char,2*N>,H> codes;
 Maps(){
   for(U x=0;x<H;x++)for(U j=0;j<2*N;j++){
     int i=j%N;U a=j<N?x:x>>N,b=j<N?x>>N:x;
     codes[x][j]=((a>>((i+N-1)%N)&1)*8+(a>>i&1)*4+(a>>((i+1)%N)&1)*2+(b>>i&1))+16*(j>=N);
   }
 }
 U step(U x,U law)const{
    U y=0;
    for(int j=0;j<2*N;j++)y|=(law>>codes[x][j]&1)<<j;
    return y;
 }
 int hit(U x,U target,U law,int h,U *tr=nullptr)const{
    U init=x;
    if(tr)tr[0]=x;
    for(int t=1;t<=h;t++){
      U y=step(x,law);if(tr&&t<=6)tr[t]=y;
      if(y==target)return t;
      if(y==x||y==init)return 0;
      x=y;
    }
    return 0;
 }
 bool canon(U x)const{
    for(int sign:{1,-1})for(int shift=0;shift<N;shift++){
      U y=0;
      for(int j=0;j<2*N;j++)y|=((x>>((sign*(j%N)+shift+N)%N+(j/N)*N))&1)<<j;
      for(U v:{0u,M,M*K,H-1})if((y^v)<x)return false;
    }
    return true;
 }
 void run(){
   vector<Item> chunks;int reps=0;long long laws=0;
   for(U x=0;x<H;x++){
     if(!(x&M)||(x&M)==M||!(x>>N)||(x>>N)==M||!canon(x))continue;
     U known=0,ones=0;
     for(int j=0;j<2*N;j++){
       U a=1u<<codes[x][j];
       known|=a;if(x>>j&1)ones|=a;
     }
     if(step(x,ones)!=x)continue;
     reps++;laws+=1ll<<(32-count(known));
     U p=0,free=~known;
     while(count(free)>16){p|=free&-free;free&=free-1;}
     for(U u=p;;u=(u-1)&p){chunks.push_back({x,known|p,ones|u});if(!u)break;}
   }
   cout<<"n "<<N<<" representatives "<<reps<<" law completions "<<laws<<endl;
   vector<array<long long,6>> stats(chunks.size());vector<string> lines(chunks.size());
   #pragma omp parallel for schedule(dynamic)
   for(int a=0;a<(int)chunks.size();a++){
     auto [T,known,ones]=chunks[a]; auto &q=stats[a];ostringstream log;
     const U m=~known;
     for(U u=m;;u=(u-1)&m){
       U law=ones|u,sc=0,zc=0,fragile=0;U tx[2*N][7];
       for(int j=0;j<N;j++){
          int h=hit(T^(1u<<j),T,law,16,tx[j]);
          if(h>=3)sc|=1u<<j;
          if(!h&&((law>>(codes[T][j]^1))^(T>>j))&1)fragile|=1u<<j;
       }
       if(sc&&fragile){
         for(int j=N;j<2*N;j++){
           int h=hit(T^(1u<<j),T,law,16,tx[j]);
           if(h>=3)zc|=1u<<(j-N);
         }
         bool passed=false,priced=false,both=false,grow=false;
         for(int i=0;i<N;i++)if(sc>>i&1)for(int d=0;d<N;d++)if(i!=d&&(zc>>d&1)){
           U cand=fragile&~((1u<<i)|(1u<<d));if(!cand)continue;
           U tc[7];int end=hit(T^(1u<<i)^(1u<<(d+N)),T,law,16,tc);
           for(int t=2;t<=6&&t<end;t++){
             U x=tx[i][t],y=tx[d+N][t],z=tc[t];
             if(x==T||y==T)break;
             if(x==y||x==z||y==z)continue;
             U jmask=cand&(((T^x)&(T^y)&~(T^z))>>N);
             for(;jmask;jmask&=jmask-1){
               int j=__builtin_ctz(jmask);
               bool ok=true;int price=0,up=0;
               U v[4]={T,y,x,z};
               for(int k=0;k<4;k++){
                 U w=step(v[k],law);
                 if(!(((law>>(codes[v[k]][j]^1))^(w>>j))&1)){ok=false;break;}
                 if((w^T)>>j&1)price|=1<<k;
                 if(count(w^T)>count(v[k]^T))up|=1<<k;
                 if(hit(w^(1u<<j),T,law,H)){ok=false;break;}
               }
               if(!ok)continue;
               passed=true;priced|=price!=0;both|=(price&6)==6;grow|=(price&up&6)==6;
               q[4]++;q[5]+=price!=0;
               if(N<=4||((price&up&6)==6&&q[3]==0&&q[4]<=2))
                 log<<(law&65535)<<','<<(law>>16)<<','<<(T&M)<<','<<(T>>N)<<','<<i<<','<<d<<','<<j<<','<<t<<','<<price<<','<<up<<'\n';
             }
           }
         }
         q[0]+=passed;q[1]+=priced;q[2]+=both;q[3]+=grow;
       }
       if(!u)break;
     }
     lines[a]=log.str();
   }
   string p="results/small"+to_string(N);
   ofstream out(p+".csv");out<<"f,g,s,z,i,d,j,t,cost,worse\n";for(auto &s:lines)out<<s;
   ofstream n(p+"_stats.csv");n<<"n,representatives,completions,permanent,price,dual,growth,sites,priced_sites\n"<<N<<","<<reps<<","<<laws;
   for(int k=0;k<6;k++){long long total=0;for(auto&r:stats)total+=r[k];cout<<total<<' ';n<<','<<total;}n<<'\n';cout<<endl;
 }
};
int main(int argc,char**argv){
 if(argc!=2)return 2;
 switch(stoi(argv[1])){case 3:Maps<3>().run();break;case 4:Maps<4>().run();break;case 5:Maps<5>().run();break;default:return 2;}
}

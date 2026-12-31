/* Separate check of the n <= 6 negative results and the exact six-site law set.
 * Enumerate unordered candidate pairs modulo rotations, reflection and both color changes.
 * Keep just one per orbit. No monotone assumption on transient paths. */
#include <bits/stdc++.h>
using namespace std;
using U=uint32_t;
template<int N> struct Audit{
 static constexpr int K=1<<N,M=K-1,H=1<<(2*N);
 array<array<unsigned char,2*N>,H> shift{};
 struct Part{U mask=0,ones=0;};
 Part part[H];
 vector<vector<int>> images;
 int code(int x,int i,int layer){
    int u=(x>>(N*layer))&M,v=(x>>(N*(1-layer)))&M;
    int a=0;
    for(int k=-1;k<=1;k++)a=a*2+((u>>((i+N+k)%N))&1);
    return 2*a+(v>>i&1);
 }
 Audit(){
   for(int x=0;x<H;x++)for(int k=0;k<2*N;k++){
     int pos=code(x,k%N,k/N)+16*(k/N);
     shift[x][k]=pos;part[x].mask|=1u<<pos;part[x].ones|=U((x>>k)&1)<<pos;
   }
   for(int sign:{1,-1})for(int rot=0;rot<N;rot++)for(int flip:{0,M,M<<N,H-1}){
     vector<int> t(H);
     for(int x=0;x<H;x++){
       for(int i=0;i<2*N;i++)t[x]|=((x>>(((i%N)*sign+rot+N)%N+(i/N)*N))&1)<<i;
       t[x]^=flip;
     }
     images.push_back(move(t));
   }
 }
 int next(int x,U rule)const{
   int y=0;
   for(int j=0;j<2*N;j++)y|=(rule>>shift[x][j]&1)<<j;
   return y;
 }
 U transform(U rule,int rev,int s,int z){
   U r=0;
   for(int layer=0;layer<=1;layer++)for(int k=0;k<16;k++){
      int f=layer?z:s,a=layer?s:z;
      int j=rev?((k&1)|(k&4)|((k&2)<<2)|((k&8)>>2)):k;
      int pos=j^(f*14+a);
      r|=U((rule>>(layer*16+pos)&1)^f)<<(layer*16+k);
   }
   return r;
 }
 void run(){
   vector<pair<int,int>> pairs;
   for(int a=0;a<H;a++){
     int s=a&M;
     if(!s||s==M)continue;
     for(int b=0;b<H;b++){
       int u=b&M;
       if(!u||u==M||__builtin_popcount(s^u)!=2||__builtin_popcount(s)>=__builtin_popcount(u))continue;
       auto minpair=make_pair(a,b);
       for(auto&im:images){
         int x=im[a],y=im[b];if(__builtin_popcount(x&M)>__builtin_popcount(y&M))swap(x,y);
         minpair=min(minpair,make_pair(x,y));
       }
       if(minpair!=make_pair(a,b))continue;
       U r=part[a].ones|part[b].ones;
       if(next(a,r)!=a||next(b,r)!=b)continue;
       pairs.push_back({a,b});
     }
   }
   long long visits=0,hits=0;
   set<U> laws;
   #pragma omp parallel for schedule(dynamic,2) reduction(+:visits,hits)
   for(int i=0;i<(int)pairs.size();i++){
     auto [a,b]=pairs[i];U ref=part[a].ones|part[b].ones,free=~(part[a].mask|part[b].mask);
     int diff=(a^b)&M;int d=__builtin_ctz(diff),q=__builtin_ctz(diff^(1<<d));
     for(U j=free;;j=(j-1)&free){
        visits++;U r=ref|j;
        auto good=[&](int t,int k){
           int u=t^(1<<k);
           for(int i=0;i<8;i++){
             int v=next(u,r);
             if(v==t)return true;
             if(v==u)return false;
             u=v;
           }
           return false;
        };
        bool ok=good(a,d)&&good(b,q);
        if(ok)for(int k=0;k<N&&ok;k++)ok=good(a,k)&&good(b,k);
        if(ok){
           bool yes=false;
           for(int k:{d,q}){
             int s=(a&M)^(1<<k);bool fail=true;
             for(int t:{a,b}){
                 int u=s;
                 for(int j=0;j<8;j++)u=next((t&~M)|u,r)&M;
                 if(u==(t&M))fail=false;
             }
             yes|=fail;
           }
           if(yes){
             hits++;
             #pragma omp critical
             {
                for(int h=0;h<8;h++)laws.insert(transform(r,h&1,h>>1&1,h>>2));
             }
           }
        }
        if(!j)break;
     }
   }
   string file="results/audit"+to_string(N);
   ofstream out(file+".csv");out<<"f,g\n";for(auto v:laws)out<<(v&65535)<<","<<(v>>16)<<"\n";
   ofstream meta(file+"_stats.csv");meta<<"n,pair_reps,checks,hits,unique_laws\n"<<N<<","<<pairs.size()<<","<<visits<<","<<hits<<","<<laws.size()<<"\n";
 }
};
int main(){
 Audit<4>().run();Audit<5>().run();Audit<6>().run();
}

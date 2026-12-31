/* Second counting method. Use actual wiring 1. Represent P by physical effects in this wiring.
 * Normalize h of target X to 2, h of target Y to 3 (partners) or 1 (different pairs).
 * Simultaneously propagate all eight starts. At a consistent leaf check alternate paths
 * and the transfer condition on outputs, without assuming memory encoding. */
#include <bits/stdc++.h>
using namespace std;
using Long=long long;
constexpr int mir[5]={1,0,3,2,4},r[4]={0,2,1,3};
struct Total{
 Long m1=0,m2=0,count=0,x=0,k=0,both=0,all=0,detour=0,vanish=0,swap=0,price=0;
 Long kAB=0,kBA=0,kAABB=0,kSync=0,kBoth=0,kRandom=0,kFair=0;
 void add(const Total &u){kAB+=u.kAB;kBA+=u.kBA;kAABB+=u.kAABB;kSync+=u.kSync;kBoth+=u.kBoth;kRandom+=u.kRandom;kFair+=u.kFair;
  m1+=u.m1;m2+=u.m2;count+=u.count;x+=u.x;k+=u.k;both+=u.both;all+=u.all;
  detour+=u.detour;vanish+=u.vanish;swap+=u.swap;price+=u.price;
 }
};
struct Test{
 int P[20],M[15],goal[2],init[8],B;
 Total t;
 int needed,howmany;
 int eval(int v){
    if(P[v]<0){needed=v;howmany=3;return -1;}
    int u=v/4*3+P[v];
    if(M[u]<0){needed=u+20;howmany=5;return -1;}
    return 4*M[u]+(v%4^P[v]);
 }
 void assign(int k,int a){
   if(k<20)P[k]=P[4*mir[k/4]+r[k%4]]=a;
   else{
     k-=20;M[k]=a;
     if(k%3==0)M[3*mir[k/3]]=a<0?-1:mir[a];
   }
 }
 // Recompute the simultaneous frontier after a cell is revealed.
 int acceptable(){
   int v[8];memcpy(v,init,sizeof v);int owners[2]={},done=0;
   for(int step=0;step<8;step++){
     for(int j=0;j<8;j++){
       if((done>>j)&1)continue;
       if((owners[1-j%2]>>v[j])&1)return 0;
       owners[j%2]|=1<<v[j];
       int w=eval(v[j]);
       if(w<0)return -1;
       if(w==goal[j%2])done|=1<<j;
       else if(w==v[j]||w==goal[1-j%2])return 0;
       v[j]=w;
     }
     if(done==255)return 1;
   }
   return 0;
 }
 // Here wiring 1 is the one implemented directly. Reflect A to evaluate wiring 0.
 bool contest(int q,int &dest)const{
    const int originalB=goal[init[6]==16+(3-q)?0:1];
    const int originalA=4*mir[goal[2-originalB%4]/4]+originalB%4;
    int a=4,b=4;
    bool seen[100]={},hitA=false,hitB=false;
    for(int t=0;t<=100;t++){
       int i=20*a+4*b+q;
       if(seen[i])return false;
       seen[i]=true;
       hitA|=4*a+q==originalA;
       int ca=P[4*mir[a]+r[q]];
       a=mir[M[3*mir[a]+ca]];q^=r[ca];
       hitA|=4*a+q==originalA;
       hitB|=4*b+3-q==originalB;
       int cb=P[4*b+3-q];
       b=M[3*b+cb];q^=cb;
       hitB|=4*b+3-q==originalB;
       if(!ca&&!cb&&i==20*a+4*b+q){
         if(q==0||q==3||goal[2-q]!=4*b+3-q||goal[(3-q)-1]!=4*mir[a]+3-q)return false;
         dest=i;return 4*a+q==originalA?hitB:hitA;
       }
    }
    return false;
 }

 void more(int final){
   // Generate the transitions in physical coordinates. Trace only reachable states.
   int edges[100][3];bool done[100]={};
   auto next=[&](int x,int which){
      if(!done[x]){
        int a=x/20,b=x/4%5,q=x%4;
        int u=P[4*mir[a]+r[q]],v=P[4*b+(q^3)];
        int h=mir[M[3*mir[a]+u]],k=M[3*b+v];
        edges[x][0]=20*h+4*b+(q^r[u]);
        edges[x][1]=20*a+4*k+(q^v);
        edges[x][2]=20*h+4*k+(q^v^r[u]);
        done[x]=true;
      }
      return edges[x][which];
   };
   auto back=[&](int order){
      for(int j=0;j<4;j++){
         int x=final/4*4+j;
         bitset<100> seen;
         while(x!=final){
           if(seen[x])return false;
           seen.set(x);
           if(order==0)x=next(next(x,0),1);
           if(order==1)x=next(next(x,1),0);
           if(order==2)x=next(next(next(next(x,0),0),1),1);
           if(order==3)x=next(x,2);
         }
      }
      return true;
   };
   bool ab=back(0),ba=back(1);
   t.kAB+=ab;t.kBA+=ba;t.kBoth+=(ab&&ba);t.kAABB+=back(2);t.kSync+=back(3);
   int list[100],n=0;bitset<100> marked;
   auto put=[&](int x){if(!marked[x]){list[n++]=x;marked.set(x);}};
   put(99);for(int d=0;d<4;d++)put(final^d);
   for(int j=0;j<n;j++){put(next(list[j],0));put(next(list[j],1));}
   // Backward reachability of the final allocation.
   bitset<100> hit;hit.set(final);
   for(;;){
     auto old=hit;
     for(int j=n;j-->0;){int x=list[j];if(hit[edges[x][0]]||hit[edges[x][1]])hit.set(x);}
     if(old==hit)break;
   }
   if(hit!=marked)return;
   t.kRandom++;
   // Greatest fixed point for infinite words split into finite nonempty
   // runs of A followed by finite nonempty runs of B, avoiding final.
   auto pre=[&](int a,bitset<100> goal){
      bitset<100> pred;
      for(;;){
        auto old=pred;
        for(int j=0;j<n;j++){
           int x=list[j],y=edges[x][a];
           if(x!=final&&(goal[y]||pred[y]))pred.set(x);
        }
        if(pred==old)return pred;
      }
   };
   marked.reset(final);
   while(marked.any()){
     auto newer=pre(0,pre(1,marked));
     if(newer==marked)return;
     marked=newer;
   }
   t.kFair++;
 }
 void label(){
    for(int k=0;k<35;k++)if((k<20?P[k]:M[k-20])<0){
       for(int u=0;u<(k<20?3:5);u++){assign(k,u);label();}
       assign(k,-1);return;
    }
    int z,tmp;if(contest(3,z)){t.m1++;t.m2+=contest(0,tmp);more(z);}
 }
 void submit(Long mult){
   bool direct=true;
   for(int g:goal)for(int e:{1,2})direct&=P[g^e]==e;
   bool same=P[goal[0]^3]==r[P[goal[1]^3]];
   bool full=direct&&same,expensive=false,lost=false,flip=false;
   for(int g:goal){
     int h=g/4;
     if(full)for(int b:{1,2,3})for(int alt:{0,1}){
       int e=P[g^b],z=3*(alt?mir[h]:h)+e;
       if(M[z]==-1){for(int v=0;v<5;v++){assign(z+20,v);submit(mult/5);}assign(z+20,-1);return;}
       int newh=alt?mir[M[z]]:M[z];
       for(int u=0;u<4;u++){
         int w=P[4*newh+((g%4)^u)];if(alt)w=r[w];
         full&=(w==(u==3?P[g^3]:u));
       }
     }
     for(int e:{1,2})if(P[g^e]!=e){
       int z=3*h+e;
       if(M[z]<0){for(int v=0;v<5;v++){assign(z+20,v);submit(mult/5);}assign(z+20,-1);return;}
       int u=4*M[z]+g%4;
       int seen=0;while(!(seen&(1<<u))){
         seen|=1<<u;u=eval(u);
         if(u<0){
           int k=needed,n=howmany;
           for(int i=0;i<n;i++){assign(k,i);submit(mult/n);}
           assign(k,-1);return;
         }
       }
       if(u!=g)expensive=true;
       if(u==goal[0]+goal[1]-g)flip=true;
       bool away=true;int v=u;
       do{away&=v%4!=g%4;v=eval(v);}while(v!=u);
       lost|=away;
     }
   }
   if(lost)label();
   t.count+=mult;t.k+=same*mult;t.x+=direct*mult;t.both+=(direct&&same)*mult;
   t.all+=full*mult;t.detour+=expensive*mult;t.vanish+=lost*mult;t.swap+=flip*mult;t.price+=(lost&&same)*mult;
 }
 void solve(Long mult){
   int ok=acceptable();if(ok==0)return;
   if(ok==1){submit(mult);return;}
   int i=needed,n=howmany;
   for(int k=0;k<n;k++){assign(i,k);solve(mult/n);}
   assign(i,-1);
 }
 Total run(int b,int u,int v,int first,int mid,int start){
   B=b;
   fill_n(P,20,-1);fill_n(M,15,-1);
   goal[0]=9;goal[1]=4*B+2;
   for(int i=0;i<2;i++){
      if(i&&B==3)break;
      int g=goal[i],mask=i?v:u;
      assign(g,0);assign(20+3*(g/4),g/4);
      for(int e=1;e<=3;e++)assign(g^e,1+((mask>>(e-1))&1));
   }
   assign(16,first);assign(19,3-first);assign(17,mid);assign(32,4);
   for(int d=1;d<=3;d++)for(int k=0;k<2;k++)init[2*d-2+k]=goal[k]^d;
   init[6]=start;init[7]=35-start;
   t={};solve(9765625ll*(b==3?405:1));
   return t;
 }
};
int main(){
 ofstream out("results/second.csv");out<<"case,normalized,priority,instant,both,transfer,cost,visible,foreign,priority_visual,main,strong,kAB,kBA,kAABB,kSync,kBoth,kRandom,kFair\n";
 for(int b:{1,3}){
   vector<Total> stats(8*(b==1?8:1)*12);
   #pragma omp parallel for schedule(dynamic)
   for(int i=0;i<(int)stats.size();i++){
    Test v;stats[i]=v.run(b,i/12%8,i/96,1+i/6%2,i/2%3,16+3*(i%2));
   }
   Total u;for(const auto&w:stats)u.add(w);
   out<<(b==1?2:1)<<','<<u.count<<','<<u.k<<','<<u.x<<','<<u.both<<','<<u.all<<','<<u.detour<<','<<u.vanish<<','<<u.swap<<','<<u.price<<','<<u.m1<<','<<u.m2<<','<<u.kAB<<','<<u.kBA<<','<<u.kAABB<<','<<u.kSync<<','<<u.kBoth<<','<<u.kRandom<<','<<u.kFair<<endl;
   cout<<b<<" done "<<u.count<<endl;
 }
}

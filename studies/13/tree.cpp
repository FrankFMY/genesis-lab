#include <bits/stdc++.h>
using namespace std;
using LL=long long;
constexpr int flip[]={0,2,1,3};
int image(int h){return h==4?4:h^1;}
struct Count{
 LL maincase=0,strongcase=0,total=0,same=0,near=0,combo=0,adaptive=0,cost=0,visible=0,foreign=0,pri_cost=0,visits=0,leaves=0;
 LL kAB=0,kBA=0,kAABB=0,kSync=0,kBoth=0,kRandom=0,kFair=0;
 void add(const Count& c){kAB+=c.kAB;kBA+=c.kBA;kAABB+=c.kAABB;kSync+=c.kSync;kBoth+=c.kBoth;kRandom+=c.kRandom;kFair+=c.kFair;maincase+=c.maincase;strongcase+=c.strongcase;total+=c.total;same+=c.same;near+=c.near;combo+=c.combo;adaptive+=c.adaptive;cost+=c.cost;visible+=c.visible;foreign+=c.foreign;pri_cost+=c.pri_cost;leaves+=c.leaves;visits+=c.visits;}
};
struct Solver{
 vector<array<int,4>> strong;
 // M[h][a], with actual wiring 0. For wiring 1 use image(M[image(h)][a]).
 int P[5][4],M[5][3],B;
 int sx[8],gg[8];
 Count ans;
 int moment[20];
 LL transfer(LL w)const{
   // In the successful immediate case, both commands are used at every stored context.
   // Force the transition rows for both actual wirings, including any unread cells.
   assert(B==2);
   for(int h:{0,2})for(int a:{1,2}){
     if(M[h][a]<0)w/=5;else if(M[h][a]!=h)return 0;
     if(M[image(h)][a]<0)w/=5;else if(M[image(h)][a]!=(h^2))return 0;
   }
   assert(w==1);return w;
 }
 // In B's mirror coordinates, it also uses wiring 0. Its view is flip[3 xor q].
 bool paircheck(int initial,int &dest)const{
   int q=initial,a=4,b=4;
   int ref=(gg[0]==1?1:2)^initial;
   int home[3]={-1,0,B};
   bool A=false,C=false;
   bool seen[100]={};
   while(true){
      int key=4*(5*a+b)+q;
      if(seen[key])return false;
      seen[key]=true;
      A|=q==ref&&a==home[ref];
      int u=P[a][q];
      if(!u&&q>=1&&q<=2&&a==home[q]&&b==home[q]){dest=key;return (q==ref?C:A);}
      q^=u;a=M[a][u];
      A|=q==ref&&a==home[ref];
      int y=flip[3^q];
      C|=y==3-ref&&b==home[3-ref];
      int v=P[b][y];
      q^=flip[v];b=M[b][v];
      C|=(y^v)==3-ref&&b==home[3-ref];
   }
 }

 // Original A coordinates, reflected B coordinates. All tables complete by this point.
 void inspect(int target){
   int next[3][100];
   for(int i=0;i<100;i++){
      int q=i%4,a=i/20,b=i/4%5;
      int u=P[a][q],v=P[b][flip[q^3]];
      int j=20*M[a][u]+4*b+(q^u);
      int k=20*a+4*M[b][v]+(q^flip[v]);
      next[0][i]=j;next[1][i]=k;next[2][i]=20*M[a][u]+4*M[b][v]+(q^u^flip[v]);
   }
   assert(next[0][target]==target&&next[1][target]==target);
   auto recover=[&](const char*pattern){
      for(int d:{1,2,3}){
          int x=target^d;
          bool marked[100]={};
          while(x!=target){
              if(marked[x])return false;
              marked[x]=true;
              for(const char*p=pattern;*p;p++)x=next[*p-'0'][x];
          }
      }
      return true;
   };
   bool ab=recover("01"),ba=recover("10");
   ans.kAB+=ab;ans.kBA+=ba;ans.kBoth+=ab&&ba;
   ans.kAABB+=recover("0011");ans.kSync+=recover("2");
   // Tarjan SCCs reachable from the four initial conditions.
   // Another bottom class prevents a.s. return. A cycle visiting both
   // turn labels is possible iff one SCC contains both labelled edges.
   int index[100]={},low[100],stack[100],size=0,num=0,group[100]={};
   bool random=true,fair=true;
   auto visit=[&](auto&& self,int x)->void{
      low[x]=index[x]=++num;stack[size++]=x;
      for(int a:{0,1}){
          int y=next[a][x];
          if(index[y]==0){self(self,y);low[x]=min(low[x],low[y]);}
          else if(!group[y])low[x]=min(low[x],index[y]);
      }
      if(low[x]!=index[x])return;
      int end=size;
      do{group[stack[--size]]=index[x];}while(stack[size]!=x);
      if(x==target)return;
      int mask=0;bool closed=true;
      for(int j=size;j<end;j++)for(int a:{0,1}){
          if(group[next[a][stack[j]]]==index[x])mask|=1<<a;
          else closed=false;
      }
      random&=!closed;fair&=mask!=3;
   };
   for(int i:{99,target^1,target^2,target^3})if(!index[i])visit(visit,i);
   assert(random||!fair);
   ans.kRandom+=random;ans.kFair+=fair;
 }
 void complete(){
    for(int h:{2,3})for(int q=0;q<4;q++)if(P[h][q]<0){
       for(int a=0;a<3;a++){P[h][q]=P[image(h)][flip[q]]=a;complete();}
       P[h][q]=P[image(h)][flip[q]]=-1;return;
    }
    for(int h=0;h<5;h++)for(int a=0;a<3;a++)if(M[h][a]<0){
       for(int y=0;y<5;y++){M[h][a]=y;if(!a)M[image(h)][a]=image(y);complete();}
       M[h][a]=-1;if(!a)M[image(h)][a]=-1;return;
    }
    int goal,tmp;if(paircheck(3,goal)){ans.maincase++;ans.strongcase+=paircheck(0,tmp);inspect(goal);}
 }
 void loss(LL mult,bool pri){
   bool wrong=false,missing=false,foreign=false;
   for(int h0:{0,B})for(int b:{1,2}){
     int g=h0==0?1:2;
     if(P[h0][g^b]==b)continue;
     int h=h0,q=g^b,a=b,steps=0,seen[20]={};
     int lastG=-1;
     while(true){
       if(a<0){
         for(int u=0;u<3;u++){
           P[h][q]=P[image(h)][flip[q]]=u;
           loss(mult/3,pri);
         }
         P[h][q]=P[image(h)][flip[q]]=-1;return;
       }
       if(M[h][a]<0){
         for(int z=0;z<5;z++){
           M[h][a]=z;if(!a)M[image(h)][0]=image(z);
           loss(mult/5,pri);
         }
         M[h][a]=-1;if(!a)M[image(h)][0]=-1;return;
       }
       q^=a;h=M[h][a];steps++;
       if(q==g&&h==h0)break;
       if(seen[h*4+q]){
         wrong=true;
         if(lastG<seen[h*4+q])missing=true;
         if(h==(h0==0?B:0)&&q==3-g)foreign=true;
         break;
       }
       if(q==g)lastG=steps;
       seen[h*4+q]=steps;
       a=P[h][q];
     }
   }
   if(wrong)ans.cost+=mult;
   if(missing){ans.visible+=mult;complete();}
   if(foreign)ans.foreign+=mult;
   if(pri&&missing)ans.pri_cost+=mult;
 }
 void emit(){
    for(int h=0;h<4;h++)for(int a:{1,2})if(M[h][a]<0){
       for(int u=0;u<5;u++){M[h][a]=u;emit();}
       M[h][a]=-1;return;
    }
    int policy=0,mem=0;
    for(int h=4;h>=0;h--)for(int q=3;q>=0;q--)if((h%2==0)&&(h!=4||q!=2))policy=3*policy+P[h][q];
    for(int h=4;h>=0;h--)for(int a=2;a>=1;a--)mem=5*mem+M[h][a];
    strong.push_back({policy,mem,M[4][1],M[4][2]});
 }
 void finish(LL mult){
   ans.leaves++;ans.total+=mult;
   bool good=true,pri=true;
   // Compare physical direction for G=1 in both wirings at distance two.
   pri=P[0][2]==flip[P[image(B)][2]];
   for(int h:{0,B}){
     int g=h==0?1:2;
     for(int b:{1,2})if(P[h][g^b]!=b)good=false;
   }
   if(pri)ans.same+=mult;
   if(good)ans.near+=mult;
   if(!good)loss(mult,pri);
   if(good&&pri){
      ans.combo+=mult;emit();
      ans.adaptive+=transfer(mult);
   }
 }
 // moment: + or - distance to assigned target plus one, 100 while on the current stack.
 void dfs(int index,LL mult){
   if(index==8){finish(mult);return;}
   int sign=gg[index];
   int path[9],n=0,x=sx[index];
   ans.visits++;
   auto clear=[&](){while(n)moment[path[--n]]=0;};
   while(!moment[x]&&n<8){
     int h=x/4,q=x%4,a=P[h][q];
     if(a<0){
       clear();
       for(int u=0;u<3;u++){
          P[h][q]=P[image(h)][flip[q]]=u;
          dfs(index,mult/3);
       }
       P[h][q]=P[image(h)][flip[q]]=-1;return;
     }
     if(M[h][a]<0){
       clear();
       for(int z=0;z<5;z++){
          M[h][a]=z;
          if(!a)M[image(h)][0]=image(z);
          dfs(index,mult/5);
       }
       M[h][a]=-1;if(!a)M[image(h)][0]=-1;return;
     }
     moment[x]=100;path[n++]=x;x=4*M[h][a]+(q^a);
   }
   int rem=moment[x]*sign;
   if(rem>0&&rem+n<=9){
     for(int i=0;i<n;i++)moment[path[i]]=(rem+n-i)*sign;
     dfs(index+1,mult);
   }
   clear();
 }
 Count run(int b,int u,int v,int first,int mid,int order,int startA,int startB){
   B=b;
   memset(P,-1,sizeof P);memset(M,-1,sizeof M);memset(moment,0,sizeof moment);
   ans={};
   auto row=[&](int h,int g,int mask){
     int p=0;
     for(int q=0;q<4;q++){
       int a=q==g?0:1+((mask>>p++)&1);
       P[h][q]=P[image(h)][flip[q]]=a;
     }
     M[h][0]=h;M[image(h)][0]=image(h);
   };
   row(0,1,u);if(b==2)row(2,2,v);
   M[4][0]=4;P[4][0]=first;P[4][3]=3-first;P[4][1]=P[4][2]=mid;
   M[4][1]=startA;M[4][2]=startB;
   moment[1]=1;moment[4*b+2]=-1;
   int t=0;
   auto append=[&](int x,int g){sx[t]=x;gg[t++]=g;};
   append(16,order);append(19,-order);
   for(int i:{1,2,3}){append(1^i,1);append(4*b+(2^i),-1);}
   LL fac=390625LL*(b==1?5*81:1); // eight unknown active rows, plus optional idle and four ternaries.
   dfs(0,fac);
   return ans;
 }
};
int main(){
 ofstream out("results/tree.csv");
 ofstream strong("results/quick.csv");strong<<"policy,memory,L,R\n";
 out<<"case,first,home0,mid,multiplicity,normalized,priority,instant,both,transfer,cost,visible,foreign,priority_visual,main,strong,kAB,kBA,kAABB,kSync,kBoth,kRandom,kFair,leaves,visits\n";
 for(int b:{2,1})for(int first:{1,2})for(int order:{1,-1})for(int mid=0;mid<3;mid++){
    int V=b==1?1:8;
    vector<Count> a(8*V*25);vector<vector<array<int,4>>> saved(a.size());
    #pragma omp parallel for schedule(dynamic)
    for(int k=0;k<int(a.size());k++){
      if(k%5==k/5%5)continue;
      Solver y;a[k]=y.run(b,k/25%8,k/200,first,mid,order,k%5,k/5%5);saved[k]=move(y.strong);
    }
    Count c;for(auto&r:a)c.add(r);for(auto&items:saved)for(auto&r:items)strong<<r[0]<<","<<r[1]<<","<<r[2]<<","<<r[3]<<"\n";
    out<<b<<','<<first<<','<<(order==1?1:2)<<','<<mid<<','<<(b==1?4:8)<<','<<c.total<<','<<c.same<<','<<c.near<<','<<c.combo<<','<<c.adaptive<<','<<c.cost<<','<<c.visible<<','<<c.foreign<<','<<c.pri_cost<<','<<c.maincase<<','<<c.strongcase<<','<<c.kAB<<','<<c.kBA<<','<<c.kAABB<<','<<c.kSync<<','<<c.kBoth<<','<<c.kRandom<<','<<c.kFair<<','<<c.leaves<<','<<c.visits<<endl;
    cout<<b<<' '<<first<<' '<<order<<' '<<mid<<" : "<<c.total<<' '<<c.same<<' '<<c.near<<' '<<c.combo<<' '<<c.adaptive<<' '<<c.visits<<endl;
 }
}

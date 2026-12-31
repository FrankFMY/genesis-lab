#include <bits/stdc++.h>
using namespace std;
constexpr int N=24,D=(1<<24)-1;
constexpr int K=250000;
int main(){
 ofstream out("results/conditioned.csv"),wins("results/witness.csv");
 out<<"seed,runs,all8,beat_q,beat_qy,beat_qq,strict,strict_yy,oracle_equal,max_period\n";
 wins<<"seed,trial,rules,initial,first,transient,period,correct,q,qy,qq,yy,oracle,ones,yones,switches,shift_num,least\n";
 for(unsigned int seed:{675714292u,907554421u}){
   vector<string> text(K);
   long long full=0,beatq=0,beatqy=0,beatqq=0,w=0,wy=0,hits=0,maxp=0;
   #pragma omp parallel for schedule(dynamic,128) reduction(+:full,beatq,beatqy,beatqq,w,wy,hits) reduction(max:maxp)
   for(int j=0;j<K;j++){
      // Independent draws per trial by counter-indexed seed for schedule independence.
      mt19937 gen(seed+j);
      int a[24],b[8]={};
      for(int&f:a)f=gen()&255;
      a[1]=(gen()&1)?150:105;a[2]=150;
      int x0=gen()&D;
      for(int i=0;i<24;i++)for(int k=0;k<8;k++)b[k]|=((a[i]>>k)&1)<<i;
      auto F=[&](int x){
        int l=(x<<1)|(x>>23),r=(x>>1)|((x&1)<<23);
        int a0=~x&~r,a1=~x&r,a2=x&~r,a3=x&r;
        return (~l&((a0&b[0])|(a1&b[1])|(a2&b[2])|(a3&b[3])))|(l&((a0&b[4])|(a1&b[5])|(a2&b[6])|(a3&b[7])));
      };
      // Floyd's cycle decomposition. No cutoff on the period.
      int x=F(x0),y=F(F(x0));
      while(x!=y){x=F(x);y=F(F(y));}
      x=x0;int t=0;
      while(x!=y){x=F(x);y=F(y);t++;}
      int head=x;
      int h[8][2]={},p[2][2]={},v[4][2]={},u[4][2]={},k[4][2]={};
      long long n=0,r=0,d=0,ones=0,yones=0;
      int prev=x;x=F(x);
      do{
         int z=F(x),ahead=F(z),X=z&1,A=x&1,B=(x>>3)&1,Y=(z>>3)&1,U=(ahead>>1)&1;
         assert(U==(X^A^B));
         n++;r+=U==Y;d+=X^Y;ones+=U;yones+=Y;
         h[X*4+A*2+B][Y]++;p[X][Y]++;v[X*2+B][Y]++;u[X*2+A][Y]++;k[B*2+(prev>>3&1)][Y]++;
         prev=x;x=z;
      }while(prev!=head);
      maxp=max(maxp,n);
      int lmin=n;for(auto&c:h)lmin=min(lmin,c[0]+c[1]);
      if(!lmin)continue;
      full++;
      auto best=[](auto&c){int s=0;for(auto&i:c)s+=max(i[0],i[1]);return s;};
      int bq=best(p),bqy=best(v),bqq=best(u),byy=best(k),oracle=best(h);
      beatq+=r>bq;beatqy+=r>bqy;beatqq+=r>bqq;
      if(r<=max(bqy,bqq))continue;
      w++;wy+=r>byy;hits+=r==oracle;
      ostringstream os;
      os<<seed<<","<<j<<",";
      for(int i=0;i<24;i++)os<<(i?" ":"")<<a[i];
      os<<","<<x0<<","<<head<<","<<t<<","<<n<<","<<r<<","<<bq<<","<<bqy<<","<<bqq<<","<<byy<<","<<oracle<<","<<ones<<","<<yones<<","<<n-r<<","<<d*d+(n-d)*(n-d)<<","<<lmin<<"\n";
      text[j]=os.str();
   }
   for(auto&s:text)wins<<s;
   out<<seed<<","<<K<<","<<full<<","<<beatq<<","<<beatqy<<","<<beatqq<<","<<w<<","<<wy<<","<<hits<<","<<maxp<<"\n";
 }
}

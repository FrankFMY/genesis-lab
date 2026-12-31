#include <bits/stdc++.h>
using namespace std;
using U=uint32_t;
const U D=(1u<<24)-1;
U L(U x){return ((x<<1)|(x>>23))&D;}
U R(U x){return (x>>1)|((x&1)<<23);}
struct Law{
 U b[8];
 U apply(U x) const{
  U l=L(x),r=R(x);
  U a0=~x&~r,a1=~x&r,a2=x&~r,a3=x&r;
  return (~l&((a0&b[0])|(a1&b[1])|(a2&b[2])|(a3&b[3])))|(l&((a0&b[4])|(a1&b[5])|(a2&b[6])|(a3&b[7])));
 }
 bool move(){
   bool ch=false;
   for(auto&x:b){U l=L(x),r=R(x),v=(l&r)|((l|r)&x);ch|=v!=x;x=v;}
   return ch;
 }
 int at(int i)const{int f=0;for(int j=0;j<8;j++)f|=((b[j]>>i)&1)<<j;return f;}
 U where(int f)const{U c=D;for(int j=0;j<8;j++)c&=((f>>j)&1)?b[j]:~b[j];return c;}
 U pair()const{U a=where(150);return (a|where(105))&(L(a)|R(a));}
};
int main(int argc,char**argv){
 int base=argc>1?atoi(argv[1]):0; const int H=10000;
 const int batches=500;
 ofstream out("results/audit_series"+to_string(base)+".csv"),win("results/both"+to_string(base)+".csv");
 out<<"stream,runs,unstable,pair_at_start,pair_at_end,new_worlds,new_locations,new_all8,both_worlds,both_locations,both_yy,both_no150,max_period\n";
 win<<"stream,batch,trial,site,direction,initial,initial_rules,settle,settled,final_rules,entry,transient,period,correct,q,qy,qq,yy,oracle,least,initial_has150\n";
 vector<string> tables(batches),metrics(batches);
 long long us=0,st=0,nd=0,nw=0,nl=0,all=0,sw=0,sl=0,sy=0,zero=0,maxp=0;
 #pragma omp parallel for schedule(dynamic) reduction(+:us,st,nd,nw,nl,all,sw,sl,sy,zero) reduction(max:maxp)
 for(int batch=0;batch<batches;batch++){
   seed_seq seq{3295791716u,11u,8u,(U)base,(U)batch};mt19937 gen(seq);
   ostringstream os,mm;
   for(int j=0;j<H;j++){
     Law src;
     for(U &v:src.b)v=gen()&D;
     U z=gen()&D;
     bool before=src.pair();st+=before;
     Law B=src;int t=0;
     while(t<24&&B.move())t++;
     if(t==24){us++;continue;}
     U mask=B.pair();nd+=mask!=0;
     if(!mask||before)continue;
     nw++;
     U x=z;Law A=src;
     for(int q=0;q<t;q++){x=A.apply(x);A.move();}
     U start=x;
     assert(!memcmp(&A,&B,sizeof(A)));
     auto F=[&](U x){return B.apply(x);};
     U y=F(F(x));x=F(x);
     while(x!=y){x=F(x);y=F(F(y));}
     x=start;int transient=0;
     while(x!=y){x=F(x);y=F(y);transient++;}
     vector<U>C;C.push_back(x);
     for(y=F(x);y!=x;y=F(y))C.push_back(y);
     int n=C.size();maxp=max(maxp,(long long)n);
     bool any=false;
     for(int i=0;i<24;i++)if(mask>>i&1)for(int sign:{1,-1}){
       if(B.at((i+sign+24)%24)!=150)continue;
       nl++;if(n<8)continue;
       auto bit=[&](int t,int j){return C[(t+n)%n]>>((i+sign*j+24)%24)&1;};
       int h[8][2]={},p[2][2]={},v[4][2]={},u[4][2]={},k[4][2]={},r=0;
       for(int a=0;a<n;a++){
         int X=bit(a,-1),aa=bit(a-1,-1),bb=bit(a-1,2),Y=bit(a,2),U1=bit(a+1,0);
         assert(U1==(X^aa^bb));r+=U1==Y;
         h[X*4+aa*2+bb][Y]++;p[X][Y]++;v[X*2+bb][Y]++;u[X*2+aa][Y]++;k[bb*2+bit(a-2,2)][Y]++;
       }
       int lmin=n;for(auto&c:h)lmin=min(lmin,c[0]+c[1]);
       if(!lmin)continue;
       all++;
       auto best=[](auto&c){int s=0;for(auto&i:c)s+=max(i[0],i[1]);return s;};
       int bq=best(p),bqy=best(v),bqq=best(u),byy=best(k),oracle=best(h);
       
       int tab[2][6][6][4][2]={};int pred=0;
       for(int a=0;a<n;a++){
         int w[6]={int(bit(a,-1)),int(bit(a-1,-1)),int(bit(a-1,2)),int(bit(a-2,2)),int(bit(a,2)),int(bit(a+1,2))};
         pred+=bit(a+1,0)==bit(a+2,2);
         for(int mode=0;mode<2;mode++)for(int q=0;q<4+mode*2;q++)for(int b=0;b<q;b++){
             tab[mode][q][b][2*w[q]+w[b]][bit(a+2*mode,2)]++;
         }
       }
       int opt[2]={};
       for(int mode=0;mode<2;mode++)for(int q=0;q<4+mode*2;q++)for(int b=0;b<q;b++)opt[mode]=max(opt[mode],best(tab[mode][q][b]));
       mm<<base<<","<<batch<<","<<j<<","<<i<<","<<sign<<","<<n<<","<<r<<","<<max(bqy,bqq)<<","<<opt[0]<<","<<pred<<","<<opt[1]<<","<<!!src.where(150)<<"\n";
       if(r<=opt[0]||pred<=opt[1])continue;
       any=true;sl++;sy+=r>byy;zero+=!src.where(150);
       os<<base<<","<<batch<<","<<j<<","<<i<<","<<sign<<","<<z<<",";
       for(int k=0;k<24;k++)os<<(k?" ":"")<<src.at(k);
       os<<","<<t<<","<<start<<",";
       for(int k=0;k<24;k++)os<<(k?" ":"")<<B.at(k);
       os<<","<<x<<","<<transient<<","<<n<<","<<r<<","<<bq<<","<<bqy<<","<<bqq<<","<<byy<<","<<oracle<<","<<lmin<<","<<!!src.where(150)<<"\n";
     }
     sw+=any;
   }
   tables[batch]=os.str();metrics[batch]=mm.str();
 }
 ofstream met("results/rich"+to_string(base)+".csv");
 met<<"stream,batch,trial,site,direction,period,now,baseline,now_best,future,future_best,initial_has150\n";
 for(auto&s:metrics)met<<s;
 for(auto&s:tables)win<<s;
 out<<base<<","<<batches*H<<","<<us<<","<<st<<","<<nd<<","<<nw<<","<<nl<<","<<all<<","<<sw<<","<<sl<<","<<sy<<","<<zero<<","<<maxp<<"\n";
}

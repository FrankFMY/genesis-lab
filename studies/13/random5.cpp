#include <bits/stdc++.h>
using namespace std;
using U=uint32_t;
int f(int q){return q==1?2:q==2?1:q;}
int s(int h){return h==4?4:h^1;}
struct Machine{
 int P[5][4],M[5][5];
 void init(mt19937 &rng){
    // Rejection removes the last integer, since 2^32-1 is divisible by 3 and 5.
    auto sample=[&](int n){U x=rng();while(x==UINT32_MAX)x=rng();return int(x%n);};
    for(int h:{0,2,4}){
      for(int q=0;q<4;q++){
        if(h==4&&q==2)continue;
        P[h][q]=P[s(h)][f(q)]=sample(3);
      }
      for(int k=0;k<5;k++){
        if(h==4&&(k==2||k==4))continue;
        int a=h==4&&k==0?4:sample(5);
        M[h][k]=a;M[s(h)][k?k+(k%2?1:-1):0]=s(a);
      }
    }
 }
 int next(int x,int b,int a=-1){
    int q=x&3,h=x>>2;if(a<0)a=P[h][q];
    int e=a?(b?3-a:a):0;
    return (q^e)+4*M[h][a?2*a-2+e:0];
 }
 int rest(int x,int b){
    for(int k=0;k<=8;k++){int y=next(x,b);if(y==x)return x;x=y;}
    return -1;
 }
 long long code(bool m){long long z=0;for(int h=4;h>=0;h--)for(int k=m?4:3;k>=0;k--)z=z*(m?5:3)+(m?M[h][k]:P[h][k]);return z;}
};
int main(int argc,char**argv){
 if(argc!=4)return 2;
 U seed=stoul(argv[1]);int B=stoi(argv[2]); string key="results/"+string(argv[3]);
 vector<string> tables(B);vector<array<int,14>> stats(B);
 #pragma omp parallel for schedule(dynamic)
 for(int k=0;k<B;k++){
   seed_seq seq{seed,U(k)};mt19937 rng(seq);auto &d=stats[k];ostringstream log;
   for(int j=0;j<10000;j++){
     Machine a;a.init(rng);
     if(a.P[4][0]+a.P[4][3]!=3)continue;
     d[0]++;
     int homes[2][2];bool ok=true;
     for(int m=0;m<2;m++){
       int u=a.rest(16,m),v=a.rest(19,m);homes[m][0]=u;homes[m][1]=v;
       if(u<0||v<0||f(u&3)!=(v&3)||f(u&3)==(u&3))ok=false;
     }
     if(!ok)continue;d[1]++;
     int same=0,near=0,restore=0,detour=0,visible=0,rev=0,after=0,always=0;int pri[2][3]={};
     for(int m=0;m<2;m++)for(int x:homes[m]){
        int g=x&3;pri[m][g]=(a.next(x^3,m)^(x^3))&3;
        for(int b:{1,2,3}){
          int start=x^b;int y=a.next(start,m),e=(y^start)&3;
          if(b!=3&&e==b)near++;
          bool ret=a.rest(start,m)==x;restore+=ret;
          int u=start;for(int t=0;t<20&&u!=x;t++)u=a.next(u,m);always+=u==x;
          if(ret&&b!=3&&e&&e!=b){
            int z=a.next(start,m,m?3-b:b);bool miss=true,away=true;
            for(int t=0;t<40;t++){if(z==x)miss=false;if(t>=20&&(z&3)==g)away=false;z=a.next(z,m);}
            detour+=miss;visible+=away;
          }
        }
     }
     for(int g:{1,2})same+=pri[0][g]&&pri[0][g]==pri[1][g];
     for(int m=0;m<2;m++)for(int x:homes[m])for(int b:{1,2,3})for(int alt:{0,1}){
       int g=x&3,w=m^alt,y=a.next(x^b,w);
       bool pass=(y&3)!=((x^b)&3);
       for(int r=0;r<4;r++){
          int z=(y&~3)|(g^r);int e=(z^a.next(z,w))&3;
          pass&=e==(r==3?pri[0][g]:r);
       }
       if(alt)rev+=pass;else after+=pass;
     }
     bool full=restore==12,all=always==12,price=full&&detour,im=full&&near==8&&same==2;
     d[2]+=full;d[3]+=all;d[4]+=full&&near==8;d[5]+=full&&same==2;d[6]+=im;d[7]+=im&&rev==12;d[8]+=im&&rev==12&&after==12;
     d[9]+=price;d[10]+=full&&visible;d[11]+=full&&visible&&same==2;d[12]+=detour>0;d[13]+=visible>0;
     log<<k<<','<<j<<','<<a.code(0)<<','<<a.code(1);
     for(auto &line:homes)for(int u:line)log<<','<<u;
     log<<','<<restore<<','<<always<<','<<near<<','<<same<<','<<rev<<','<<after<<','<<detour<<','<<visible<<'\n';
   }
   tables[k]=log.str();
 }
 ofstream fo(key+".csv");fo<<"batch,trial,P,M,u0,v0,u1,v1,restore,ever,near,same,rev,after,detour,visible\n";for(auto &u:tables)fo<<u;
 ofstream out(key+"_stats.csv");out<<"seed,N,merged,formed,full,all,instant,priority,both,reverse,transfer,cost,visual,visual_priority,anycost,anyvisual\n"<<seed<<','<<10000*B;
 cout<<key;for(int i=0;i<14;i++){long long total=0;for(auto&r:stats)total+=r[i];out<<','<<total;cout<<" "<<total;}out<<"\n";cout<<endl;
}

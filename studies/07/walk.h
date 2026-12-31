#include <bits/stdc++.h>
#include <immintrin.h>
using namespace std;
using U=uint64_t;
struct State{
 U a[5],b[5]; // active includes ready b 
 bool operator==(const State&o)const{return !memcmp(this,&o,sizeof(o));}
 bool empty()const{return !(a[0]|a[1]|a[2]|a[3]|a[4]);}
 int n()const{int s=0;for(auto u:a)s+=__builtin_popcountll(u);return s;}
};
U to[5][5],fromM[5][5];
int numC[5];int lab[5][64];
vector<string> cycles;
State beginS{};
void setup(int N=5,int minlen=3){
 for(int len=minlen;len<=N;len++){
 string p="ABCDE";p.resize(N);
 do{
   if(*min_element(p.begin(),p.begin()+len)!=p[0]||!is_sorted(p.begin()+len,p.end()))continue;
   string c=p.substr(0,len);int id=cycles.size();cycles.push_back(c);
   for(int j=0;j<len;j++){
     int i=c[j]-'A',prev=c[(j+len-1)%len]-'A',nxt=c[(j+1)%len]-'A',k=numC[i]++;
     U b=1ull<<k;lab[i][k]=id;
     beginS.a[i]|=b;
     to[i][nxt]|=b;fromM[i][prev]|=b;
   }
 }while(next_permutation(p.begin(),p.end()));
 }
}
inline U movebits(U x,U src,U dest){
#ifdef __BMI2__
 return _pdep_u64(_pext_u64(x,src),dest);
#else
 U out=0;
 while(src){if(x&src&(-src))out|=dest&(-dest);src&=src-1;dest&=dest-1;}
 return out;
#endif
}
inline State nextS(State s,int i){
 State t=s;
 for(int j=0;j<5;j++)if(j!=i){
    t.a[j]|=movebits(s.b[i],to[i][j],fromM[j][i]);
    t.b[j]|=s.a[j]&to[j][i];
 }
 t.a[i]=t.b[i]=0;return t;
}
struct Hash{
 size_t operator()(const State&s)const{
   U h=17;
   for(int i=0;i<5;i++)h=h*0x9e3779b97f4a7c15ull+(s.a[i]+(s.b[i]<<2));
   return h^(h>>27);
 }
};

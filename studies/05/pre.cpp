#include "world.h"
#include <cassert>
double brute(const DNA& d,int h,double p,int s,int w){
 if(!h)return 0;
 int x=w>>1, y=w&1;auto g=d[s];
 int z=go(g,x);
 return (choose(g,x)==x)-.2*(g.m>=2)+(1-p)*brute(d,h-1,p,z,2*y+1-x)+p*brute(d,h-1,p,z,2*y+x);
}
int main(){
 mt19937 rng(543);
 for(int i=0;i<500;i++){
    DNA d{};
    for(auto& g:d)g={int(rng()%6),int(rng()%12),int(rng()%12)};
    for(int p: {0,2,5,12,50}){
       double score=0;
       for(int w=0;w<4;w++)score+=brute(d,8,p*.01,0,w)/32;
       assert(abs(score-value(d,12,p,8))<1e-12);
    }
 }
 cout<<"2500 brute force comparisons OK\n";
}

#pragma once
#include <array>
#include <cstdint>
#include <algorithm>
#include <cmath>
#include <iostream>
#include <random>
#include <string>
using namespace std;
struct Gene {int m=0,a=0,b=0;};
using DNA=array<Gene,12>;
struct Item {DNA d; long long fitness=0; uint64_t tie=0;};
inline int choose(Gene g,int x){return g.m<2?g.m:((g.m-2)>>x)&1;}
inline int go(Gene g,int x){return g.m>=2 && x ? g.b : g.a;}
// sum over a distribution of hidden states, not exposed to the policy
inline double value(const DNA& d,int n,int pct,int h=64){
    if(!pct){
        int sum=0;
        for(int z=0;z<4;z++){
            int s=0,w=z;
            for(int t=0;t<h;t++){
                auto g=d[s];int x=w>>1;
                sum+=5*(choose(g,x)==x)-(g.m>=2);
                s=go(g,x);
                w=(w%2)*2+1-x;
            }
        }
        return sum/(20.*h);
    }
    if(pct==50){
        // independent sequence for 50%, recompute by propagating just policy states
        double probs[2][12]={};probs[0][0]=1;double total=0;
        for(int t=0;t<h;t++){
            auto u=probs[t&1],v=probs[1-(t&1)];
            fill(v,v+n,0.);
            for(int i=0;i<n;i++)if(u[i]){
                auto g=d[i];total+=u[i]*(.5*(choose(g,0)==0)+.5*(choose(g,1)==1)-.2*(g.m>=2));
                v[g.a]+=u[i]*.5;v[go(g,1)]+=u[i]*.5;
            }
        }
        return total/h;
    }
    double p=pct*.01,r=1.-p,pr[2][12][4]={};
    for(int w=0;w<4;w++)pr[0][0][w]=.25;
    double sum=0;
    for(int t=0;t<h;t++){
        auto u=pr[t&1],v=pr[1-(t&1)];
        for(int i=0;i<n;i++) fill(v[i],v[i]+4,0.);
        for(int i=0;i<n;i++){
            double a=u[i][0],b=u[i][1],c=u[i][2],f=u[i][3];
            if(!(a+b+c+f))continue;
            Gene g=d[i];
            auto l=v[g.a],q=v[go(g,1)];
            sum+=(a+b)*(5*(choose(g,0)==0)-(g.m>=2))+(c+f)*(5*(choose(g,1)==1)-(g.m>=2));
            l[1]+=a*r;l[0]+=a*p;l[3]+=b*r;l[2]+=b*p;
            q[0]+=c*r;q[1]+=c*p;q[2]+=f*r;q[3]+=f*p;
        }
    }
    return sum/(5.*h);
}

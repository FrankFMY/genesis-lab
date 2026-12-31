#pragma once
#include "base.hpp"

template<int B,int M=64>struct Bank {
    int c[B]={},slot[M]={},n=0,sq=0;
    void put(int x){
        assert(0<=x&&x<B);
        auto &v=slot[n%M];
        if(n>=M){sq-=2*c[v]-1;--c[v];}
        v=x;sq+=2*c[x]+1;++c[x];++n;
    }
    int weight()const{
        int k=min(n,M);
        return B*sq+M*M-k*k;
    }
    int read(RNG &g)const{
        int j=draw(g,M);
        return j<n?slot[j]:draw(g,B);
    }
};
template<int B,int M,int K>int choose(const Bank<B,M> (&q)[K],RNG &g,bool literal=false){
    if(literal)for(;;){
        int j=draw(g,K);
        int x=q[j].read(g);
        if(q[j].read(g)==x)return j;
    }
    int w[K],total=0;
    for(int j=0;j<K;j++){w[j]=q[j].weight();total+=w[j];}
    int t=draw(g,total);
    for(int j=0;j<K;j++)if((t-=w[j])<0)return j;
    assert(false);return 0;
}

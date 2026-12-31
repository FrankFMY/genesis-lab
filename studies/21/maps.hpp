#pragma once
#include <cstdint>
#include <cassert>
#include <algorithm>
#include <fstream>
#include <iostream>
#include <iomanip>
#include <array>
#include <cmath>
#include <random>
#include <string>
using namespace std;
using U=uint64_t;
using RNG=mt19937_64;
constexpr int D=3,Q=4,L=3,N=512,R=192;
int draw(RNG &g,int n){
    U cut=(U(0)-U(n))%n,v;
    do v=g();while(v<cut);
    return v%n;
}
using Keys=array<int,D>;
using Relay=array<int,Q>;
Keys words(int i){return {i%4,i/4%4,i/16};}
template<size_t S>void shuffle_keys(array<int,S> &a,RNG &r){
    for(int i=0;i<int(S);++i){a[i]=i;swap(a[i],a[draw(r,i+1)]);}
}
struct Map{
    Keys parent{};
    Relay code[D]{};
    void init(RNG &g){
        shuffle_keys(parent,g);
        for(auto &k:code)shuffle_keys(k,g);
    }
    Keys apply(const Keys &x)const{
        Keys y;
        for(int j=0;j<D;j++)y[j]=code[j][x[parent[j]]];
        return y;
    }
};
using World=array<Map,L>;
int source(const World &w,int j){
    for(int t=L-1;t>=0;t--)j=w[t].parent[j];
    return j;
}

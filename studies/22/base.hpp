#pragma once
#include <array>
#include <algorithm>
#include <cstdint>
#include <random>
#include <fstream>
#include <cassert>
#include <iostream>
#include <cmath>
#include <string>
#include <iomanip>
using namespace std;
using U=uint64_t;
using RNG=mt19937_64;
constexpr int N=512;
int draw(RNG &g,int n){
    U cut=(U(0)-U(n))%n,v;
    do v=g();while(v<cut);
    return v%n;
}
template<size_t S>array<int,S> perm(RNG &g){
    array<int,S> a{};
    for(int i=0;i<int(S);++i){a[i]=i;swap(a[i],a[draw(g,i+1)]);}
    return a;
}
using Row=array<int,3>;
using Code=array<int,4>;
RNG master(int k){
    ifstream f("seeds.txt");U u=0;
    for(int i=0;i<k;i++)f>>u;
    assert(f);return RNG(u);
}
int topic(RNG &g,const Row &r){
    int i=draw(g,r[0]+r[1]+r[2]);
    return i<r[0]?0:(i<r[0]+r[1]?1:2);
}

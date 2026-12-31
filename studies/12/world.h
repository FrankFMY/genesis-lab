#pragma once
#include <bits/stdc++.h>
using namespace std;
using U=uint32_t;
struct X{U s,z;};
struct Engine{
 int n; U all;
 U f,g;
 Engine(int n=16,U f=0,U g=0):n(n),all((1u<<n)-1),f(f),g(g){}
 U rol(U a,int k)const{k=(k+n)%n;return ((a<<k)|(a>>(n-k)))&all;}
 U at(int i)const{return 1u<<((i+n)%n);}
 U eval(U rule,U a,U b)const{
   // Multiplex truth table by one bit at a time, simultaneously for all positions.
   U l=rol(a,1),r=rol(a,-1),t[8];
   for(int i=0;i<8;i++)t[i]=((0u-((rule>>(2*i))&1))&~b)|((0u-((rule>>(2*i+1))&1))&b);
   for(int i=0;i<4;i++)t[i]=(t[2*i]&~r)|(t[2*i+1]&r);
   U u=(t[0]&~a)|(t[1]&a),v=(t[2]&~a)|(t[3]&a);
   return ((u&~l)|(v&l))&all;
 }
 X go(X x)const{return {eval(f,x.s,x.z),eval(g,x.z,x.s)};}
 X tape(X x,U z,U m=31)const{return {eval(f,x.s,(m&z)|(~m&x.z)),eval(g,x.z,x.s)};}
 U shapes(U s)const{
    U a=rol(s,-1);
    return (s^a)&~(a^rol(s,-2))&~(a^rol(s,-3))&(a^rol(s,-4))&all;
 }
};
inline int count(U x){return __builtin_popcount(x);}

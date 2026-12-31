#pragma once
#include "coincidence.hpp"
using Triple=array<int,3>;
template<int M=128>struct Readout{
    Bank<4,M> cell[4][3];
    // Total variation is twice the absolute determinant divided by n squared.
    Triple greedy(int a)const{
        auto q=cell[a];
        long long u=0,v=1;Triple top{};
        for(int i=0;i<3;i++){
            const int *c=q[i].c;
            int k=clamp(q[i].n,1,M);
            long long x=abs(c[0]*c[3]-c[1]*c[2]),y=k*k;
            if(x*v>y*u){u=x;v=y;top={};}
            top[i]=x*v==y*u;
        }
        int count=top[0]+top[1]+top[2];assert(count);
        for(int &w:top)w*=6/count;
        return top;
    }
    int pick(int a,RNG &g)const{
        if(draw(g,4)==0)return draw(g,3);
        auto w=greedy(a);int r=draw(g,6);
        return (r>=w[0])+(r>=w[0]+w[1]);
    }
};
struct Device {
    Triple role,code;
    int mask;
    Device(RNG &g){
        role=perm<3>(g);
        for(int &x:code)x=draw(g,4);
        mask=draw(g,4);
    }
    int button(int x)const{return find(role.begin(),role.end(),x)-role.begin();}
};
struct Stats {
    int n=0,prior=0,right=0,other=0,fixes=0,harm=0;
    Triple count{};
    void add(int k,int b,int x,int s,bool extra){
        ++n;++count[k];prior+=b==s;right+=x==s;other+=extra;
        fixes+=b!=s&&x==s;harm+=b==s&&x!=s;
    }
    void emit(ostream &o)const{
        o<<n;
        for(int j:count)o<<','<<j;
        o<<','<<prior<<','<<right<<','<<other<<','<<fixes<<','<<harm<<'\n';
    }
};
const string fields="n,W,E,N,prior,right,other,fixes,harm\n";

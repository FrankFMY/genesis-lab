#pragma once
#include "memory.hpp"
constexpr int M=64,T=1024;
struct Bank{
    int slot[M]={},n=0,c[3][4][4]={},z[3][4]={},y[3][4]={},j[3]={},squares=0;
    long long num=0,den=1;
    void change(int key,int delta){
        int k=key/16,u=key/4%4,v=key%4;
        int &t=c[k][u][v];
        squares+=2*delta*t+1;
        t+=delta;z[k][u]+=delta;y[k][v]+=delta;j[k]+=delta;
    }
    void receive(int key){
        int &s=slot[n%M];
        if(n>=M)change(s,-1);
        s=key;change(key,1);++n;
        long long scale=1;num=0;
        for(int k=0;k<3;k++)if(j[k]){
            int excess=0;
            for(int u=0;u<4;u++)for(int v=0;v<4;v++)
                excess+=max(0,j[k]*c[k][u][v]-z[k][u]*y[k][v]);
            num=num*j[k]+scale*excess;scale*=j[k];
        }
        den=scale*min(n,M);
    }
    int compare(const Bank &b)const{
        auto d=num*b.den-den*b.num;return (d>0)-(d<0);
    }
    int mass()const{int k=min(n,M);return 48*squares+M*M-k*k;}
};
struct Brain{
    Bank q[2][3];
    int choose(int cue,RNG &rng,int random_quarters,bool collision)const{
        auto r=q[cue];
        if(collision){
            int a=r[0].mass(),b=r[1].mass(),c=r[2].mass(),v=draw(rng,a+b+c);
            return (v>=a)+(v>=a+b);
        }
        if(draw(rng,4)<random_quarters)return draw(rng,3);
        int tie[3]={0},m=1;
        for(int a=1;a<3;a++){
            int b=r[a].compare(r[tie[0]]);
            if(b>0)m=0;
            if(b>=0)tie[m++]=a;
        }
        return tie[draw(rng,m)];
    }
};
struct Tally{
    int n=0,x[3]={},hits=0,asks=0,right=0,off=0,alloff=0;
    void add(int k,int j,int truth,int read,int blocked){
        ++n;++x[k];hits+=read==truth;alloff+=blocked==truth;
        if(!j){++asks;right+=read==truth;off+=blocked==truth;}
    }
    void emit(ostream &s)const{
        s<<n<<','<<x[0]<<','<<x[1]<<','<<x[2]<<','<<hits<<','<<asks<<','<<right<<','<<off<<','<<alloff<<'\n';
    }
};

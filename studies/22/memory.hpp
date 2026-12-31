#pragma once
#include "base.hpp"

using Point=array<int,6>;
Point point(int group,int i){
    int x=i&3,y=(i>>2)&3,z=i>>4;
    return {x,y,z,(x+y+group)%4,(y+z+group/4)%4,(x+z+group/16)%4};
}
struct Rule{
    int coordinate;
    Code f;
    int operator()(Point x)const{return f[x[coordinate]];}
};
struct Lesson{
    int w[6][4][4]={};
    void see(Point x,int label){
        for(int i=0;i<6;i++)++w[i][x[i]][label];
    }
    Code scores(Point x)const{
        Code c{};
        for(int i=0;i<6;i++)for(int k=0;k<4;k++)c[k]+=w[i][x[i]][k];
        return c;
    }
    // Lowest code in a tie. Clean lessons always have a unique winner.
    int read(Point x)const{
        Code c=scores(x);
        return max_element(c.begin(),c.end())-c.begin();
    }
};
Lesson external(const Rule &r,int group){
    Lesson dst;
    for(int i=0;i<64;i++){
        auto x=point(group,i);
        dst.see(x,r(x));
    }
    return dst;
}
Lesson rehearse(const Lesson &source,int group,bool twist=false){
    Lesson dst;
    for(int i=0;i<64;i++){
        auto x=point(group,i);
        dst.see(x,(source.read(x)+int(twist))%4);
    }
    return dst;
}
struct Queue{
    // A block is stored as its associative counts. Filler is tagged -1.
    Lesson mem[3];
    int tag[3]={-1,-1,-1},next=0;
    void put(int t,const Lesson &v={}){
        tag[next]=t;mem[next]=v;next=(next+1)%3;
    }
    const Lesson *get(int t)const{
        for(int i=2;i>=0;i--){
            int a=(next+i)%3;
            if(tag[a]==t)return &mem[a];
        }
        return nullptr;
    }
    int read(int j,Point x,int noise)const{
        auto p=get(j);return p?p->read(x):noise;
    }
};

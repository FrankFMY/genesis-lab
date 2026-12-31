#pragma once
#include "memory.hpp"
struct Decoder{
    int kind;
    const Lesson &lesson;
    int axis=0;
    Code best{};
    Decoder(int method,const Lesson &l):kind(method),lesson(l){
        if(!kind)return;
        if(kind==1){
            for(int v=0;v<4;v++)for(int k=0;k<4;k++)best[k]+=l.w[0][v][k];
            return;
        }
        int peak=-1;
        for(int i=0;i<6;i++){
            Code f={0,1,2,3};
            if(kind==2)for(int v=0;v<4;v++){
                const int *p=l.w[i][v];
                f[v]=max_element(p,p+4)-p;
            }
            do{
                int s=0;for(int v=0;v<4;v++)s+=l.w[i][v][f[v]];
                if(s>peak){peak=s;axis=i;best=f;}
            }while(kind==3&&next_permutation(f.begin(),f.end()));
        }
    }
    int read(Point x)const{
        if(kind>=2)return best[x[axis]];
        if(!kind)return lesson.read(x);
        Code s=lesson.scores(x);
        for(int k=0;k<4;k++)s[k]=4*s[k]-6*best[k];
        return max_element(s.begin(),s.end())-s.begin();
    }
};

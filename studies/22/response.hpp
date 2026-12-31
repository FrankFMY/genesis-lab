#pragma once
#include "base.hpp"
using Score=array<long long,3>;
struct Evidence{
    int c[3][3][4][4]={};
    void see(int action,int t,int read,int later,int amount=1){c[action][t][read][later]+=amount;}
    // For unanchored readouts no code keys or reference data enter this calculation.
    Score respond(Row demand,char mode,const Code *ref=nullptr)const{
        Score s{};
        if(mode=='F')return s;
        for(int t=0;t<3;t++)for(int a=0;a<3;a++){
            Code row{},col{};int n=0;
            for(int z=0;z<4;z++)for(int y=0;y<4;y++){
                int k=c[a][t][z][y];row[z]+=k;col[y]+=k;n+=k;
            }
            for(int z=0;z<4;z++)for(int y=0;y<4;y++){
                int x=c[a][t][z][y];
                int d=3*x-c[0][t][z][y]-c[1][t][z][y]-c[2][t][z][y];
                long long v=0;
                if(mode=='D')v=max(0,d);
                if(mode=='I')v=max(0,n*x-row[z]*col[y]);
                if(mode=='A'){assert(ref);if(ref[t][z]==y)v=d;}
                s[a]+=demand[t]*v;
            }
        }
        return s;
    }
};
Row shares(const Score &s){
    auto peak=*max_element(s.begin(),s.end());
    int w=6/count(s.begin(),s.end(),peak);
    return {w*(s[0]==peak),w*(s[1]==peak),w*(s[2]==peak)};
}

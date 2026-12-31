#pragma once
#include "selector.hpp"
enum Kind{inhibit,excite,literal,uniform_choice,informed};
template<int B>struct Units{
    Bank<B,256> trace[4][3];
    Triple peaks(int adr,bool rise=false)const{
        int best=rise?-1:B*256*256+1;
        Triple ties{};
        for(int i=0;i<3;i++){
            int r=trace[adr][i].weight();
            if(rise?r>best:r<best){best=r;ties={};}
            ties[i]=r==best;
        }
        int size=ties[0]+ties[1]+ties[2];assert(size>0);
        for(int &v:ties)v*=6/size;
        return ties;
    }
    int pick(int adr,RNG &g,Kind how)const{
        if(how==uniform_choice||draw(g,4)==0)return draw(g,3);
        if(how==literal){
            // Exact replay until mismatch. Empty slots are uniformly random.
            // If all three distributions are point masses there is no mismatch.
            if(trace[adr][0].weight()+trace[adr][1].weight()+trace[adr][2].weight()==3*B*256*256)return draw(g,3);
            for(;;){
                int a=draw(g,3),v=trace[adr][a].read(g);
                if(v!=trace[adr][a].read(g))return a;
            }
        }
        auto w=peaks(adr,how==excite);
        int r=draw(g,6);return (r>=w[0])+(r>=w[0]+w[1]);
    }
};
struct Layout{
    Triple role,code;
    int mask;
    Layout(RNG &g){
        role=perm<3>(g);
        for(int &x:code)x=draw(g,8);
        mask=draw(g,4);
    }
    int button(int x)const{return find(role.begin(),role.end(),x)-role.begin();}
};
int project(int x,int omit){
    if(omit<0)return x;
    return (x&((1<<omit)-1))|((x>>(omit+1))<<omit);
}
struct Episode{
    int s,b,c,w,e,t,n,other,mark,refresh,private_noise,mix,dummy;
    Episode(RNG &rng){
        U v=rng();
        s=v&1;b=s^int(((v>>1)&3)==0);c=s^int(((v>>3)&3)==0);
        w=s^int(((v>>5)&7)>=5);
        int wrong=draw(rng,3)==0;
        e=(b==c)?(s^int(b==s&&wrong)):(((v>>8)&1)?b:c);
        n=(v>>9)&1;t=n^int(((v>>10)&15)>=9);other=(v>>14)&1;
        mark=(v>>15)&1;refresh=(v>>16)&1;private_noise=(v>>17)&1;mix=(v>>18)&15;dummy=(v>>22)&1;
    }
};

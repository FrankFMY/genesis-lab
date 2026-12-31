// Genesis 19. Neutral latching, no truth-labelled feedback. Run from this directory.
#include <array>
#include <cassert>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <random>
#include <string>
using namespace std;
using U=uint64_t;
struct Cell {
    int value=-1;
    bool fixed=false;
    int use(mt19937_64 &rng, int arity, int &n) {
        if (fixed) return value;
        U z=rng();
        if (arity==3) while (z==0) z=rng(); // 2^64 mod 3 = 1
        int v=z%arity;
        if (value==v) {fixed=true; ++n;}
        return value=v;
    }
};
struct Agent {
    Cell gate[6],step[6];
    int q=0,n=0;
    int mask(int s,mt19937_64 &rng) {
        return gate[2*q+s].use(rng,2,n);
    }
    void observe(int t,mt19937_64 &rng) {
        q=step[2*q+t].use(rng,3,n);
    }
    string code() const {
        string w;
        for (auto &v:gate) w+=char('0'+v.value);
        for (auto &v:step) w+=char('0'+v.value);
        return w;
    }
};
// Observer only. mirror=1 swaps the two narrow test profiles. Same dynamics.
bool score(const Agent &a,int mirror) {
    if (a.n!=12) return false;
    for (int d=1;d<=2;d++) {
        int c=3-d;
        int goal[12]={mirror,mirror,0,0,0,0,0,d,0,0,0,0};
        goal[2*d+1]=1;
        goal[2*c]=goal[2*c+1]=1-mirror;
        goal[6+2*c]=d;
        goal[6+2*c+1]=goal[6+2*d+1]=c;
        bool ok=true;
        for(int i=0;i<6;i++) ok&=a.gate[i].value==goal[i] && a.step[i].value==goal[6+i];
        if(ok) return true;
    }
    return false;
}
struct Record {
    Agent a;
    int age=0,q_lock=-1;
    string trace;
};
static const string alphabet="0123456789ABCDEFGHIJKLMNOPQRSTUV";
// The cue and body cancel from S,T. physical.py checks this for every body.
// P and H are variables of the environment. The agent sees only S and, if requested, T.
Record simulate(U seed,int treatment,bool log) {
    mt19937_64 rng(seed);
    Record result;
    Agent &a=result.a;
    int p=0;
    for (int t=1;t<=512;t++) {
        U z=rng();
        if(t>1 && ((treatment==0 && (z&15)==0) ||
                   (treatment==2 && (z&1)==0))) p^=1;
        int h=(z>>4)&1, s=p^(1-h);
        int m=a.mask(s,rng);
        bool test=m==s;
        if(test) a.observe(p,rng); // the second relative motor reading is T=B=P
        if(log && result.age==0)
            result.trace+=alphabet[16*p+8*s+4*m+(test?a.q:3)];
        if(result.age==0 && a.n==12) {
            result.age=t;
            result.q_lock=a.q;
        }
    }
    return result;
}
int main() {
    ifstream seeds("seeds.txt");
    ofstream out("results/development.csv"),hist("results/traces.csv"),locks("results/fixed.csv");
    out<<"condition,age,n,complete,pass,mirror\n";
    hist<<"condition,index,body,seed,age,lock_q,end_q,table,trace\n";
    locks<<"condition,n_fixed,lives\n";
    const int N=1000000;
    for(int r=0;r<3;r++) {
        string tag=std::array<string,3>{"drift","stable","fast"}[r];
        U master; seeds>>master; assert(seeds);
        mt19937_64 source(master);
        int full[513]={},pass[513]={},mirror[513]={},dist[13]={};
        for(int i=0;i<N;i++) {
            U seed=source();
            auto x=simulate(seed,r,false);
            ++dist[x.a.n];
            if(x.age==0)continue;
            ++full[x.age];
            if(score(x.a,1))++mirror[x.age];
            if(!score(x.a,0))continue;
            ++pass[x.age];
            auto y=simulate(seed,r,true);
            assert(y.a.code()==x.a.code() && y.age==x.age && y.a.q==x.a.q);
            hist<<tag<<','<<i<<','<<i%9<<','<<seed<<','<<x.age<<','<<x.q_lock<<','
                <<x.a.q<<','<<x.a.code()<<','<<y.trace<<'\n';
        }
        for(int v=0;v<=12;v++)locks<<tag<<','<<v<<','<<dist[v]<<'\n';
        for(int t=0;t<=512;t++){
            if(t){full[t]+=full[t-1];pass[t]+=pass[t-1];mirror[t]+=mirror[t-1];}
            if(t==0 || (t>=4 && (t&(t-1))==0))
                out<<tag<<','<<t<<','<<N<<','<<full[t]<<','<<pass[t]<<','<<mirror[t]<<'\n';
        }
        cout<<tag<<" complete "<<full[512]<<" passed "<<pass[512]<<" mirror "<<mirror[512]<<endl;
    }
    assert(hist && out && locks);
}

// Canonical equality patterns of button sequences. Output sufficient statistics
// for every Boolean gate, using integer counts before any ratios are taken.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <map>
#include <string>
#include <vector>
using namespace std;
using Count = uint64_t;
struct Counts {
    Count words=0, V=0, H=0, both=0, V2=0, VH=0;
};
struct Pattern {
    int q,d,part;
    array<int,9> address;
};
vector<Pattern> patterns;
map<string,int> ids;
vector<string> keys;
array<int,9> seq{};
void enumerate(int q,int i,int d) {
    if (i==q) {
        string p(d,'0');
        for (int j=0;j<q;j++) ++p[seq[j]];
        sort(p.begin(),p.end());
        auto r=ids.emplace(p,int(ids.size()));
        if (r.second) keys.push_back(p);
        patterns.push_back({q,d,r.first->second,seq});
        return;
    }
    for (int j=0;j<=d;j++) {
        seq[i]=j;
        enumerate(q,i+1,max(d,j+1));
    }
}
int main() {
    for (int q=2;q<=9;q++) enumerate(q,0,0);
    vector<vector<Counts>> sum(256,vector<Counts>(keys.size()));
    // A table maps 2*head + lamp to 2*new_head + new_lamp.
    #ifdef _OPENMP
    #pragma omp parallel for schedule(static)
    #endif
    for (int f=0;f<256;f++){
        int table[4], repeat[10][4]{};
        for(int z=0;z<4;z++){
            table[z]=(f>>(2*z))&3;
            repeat[0][z]=z;
        }
        for(int q=1;q<=9;q++)for(int z=0;z<4;z++)
            repeat[q][z]=table[repeat[q-1][z]];
        for(const auto &p:patterns){
            int n=2<<p.d;
            Count v=0,h=0,t=0;
            for(int seed=0;seed<n;seed++){
                int head=seed&1, mem=seed>>1;
                int held=repeat[p.q][2*head+(mem&1)]>>1;
                for(int j=0;j<p.q;j++){
                    int k=p.address[j];
                    int y=table[2*head+((mem>>k)&1)];
                    mem=(mem&~(1<<k))|((y&1)<<k);
                    head=y>>1;
                }
                v+=head; h+=held; t+=(head&held);
            }
            Counts &s=sum[f][p.part];
            s.words++;
            s.V+=v; s.H+=h; s.both+=t; s.V2+=v*v; s.VH+=v*h;
        }
    }
    ofstream out("results/counts.csv");
    out<<"rule,q,parts,words,seeds,V,H,both,V2,VH\n";
    for(int f=0;f<256;f++) for(size_t j=0;j<keys.size();j++){
        auto &z=sum[f][j];auto &k=keys[j]; int q=0;
        for(char b:k)q+=b-'0';
        out<<f<<','<<q<<','<<k<<','<<z.words<<','<<(2<<k.size())<<','
           <<z.V<<','<<z.H<<','<<z.both<<','<<z.V2<<','<<z.VH<<'\n';
    }
    out.close();
    if(!out) return 2;
    Count seeds=0;
    for(const auto &p:patterns)seeds+=2<<p.d;
    cout<<keys.size()<<" partitions, "<<patterns.size()<<" canonical words, "
        <<seeds*256<<" joint initial states across words and rules\n";
}

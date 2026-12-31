// Separate trace3 implementation: deques, recomputed sums, explicit cue, direct
// expected routing errors for a one-decision intervention at identical histories.
#include <fstream>
#include <random>
#include <algorithm>
#include <string>
#include <deque>
#include <map>
#include <numeric>
#include <cassert>
#include <sstream>
using namespace std;
using Z=uint64_t;
struct Bin {
    deque<int> obs;
    int total() const { return 2*accumulate(obs.begin(),obs.end(),0)-int(obs.size()); }
    void add(int b){obs.push_back(b);if(obs.size()>128)obs.pop_front();}
    int choice(int s) const {
        int v=total();
        return v>32?1:v< -32?0:s;
    }
};
int main(){
    ifstream seeds("seeds.txt"),raw("results/blocks.csv");
    ofstream out("results/budget.csv"),track("results/example.csv");
    out<<"id,world,n,broad,wrong16,broad_wrong16\n";
    track<<"block,world,episode,context,first,second,old_sum,new_sum\n";
    Z v;
    for(int k=0;k<4;k++)seeds>>v;
    mt19937_64 src(v);
    string row;
    getline(raw,row);
    const string order[6]={"012","021","102","120","201","210"};
    const string contexts[8]={"000","001","010","011","100","101","110","111"};
    for (int id=0;id<192;id++){
        mt19937_64 gen(src());
        Z init;
        do init=gen();while(init<16);
        string recent=contexts[max(0,min(7,int(init%20)-6))],hist="---";
        map<string,Bin> memory;
        int run=0;
        for(char source:order[id%6]){
            int w=source-'0';
            int p1[]={1,1+3*w,1+3*w,7,1,7-3*w,7-3*w,7};
            int n=0,all=0,risk=0,both=0,hits=0,requests=0;
            for(int t=1;t<=65536;t++){
                Z u=gen();
                int prob=p1[stoi(recent,nullptr,2)];
                int b=int(u%8)<prob;
                int h=int(int(u/8%2)==b);
                int x=(u/256)%2; // relabel with a fresh cue, neither cue nor direction matters
                int d=id%2,command=x^d;
                int s=(h?command^b:x^1^d^b)^command;
                auto &cell=memory[hist];
                int value=cell.total();
                bool wide=abs(value)<=32;
                if(t>32768){
                    int err16=value==0?8:2*(value<0?prob:8-prob);
                    n++;all+=wide;risk+=err16;both+=wide*err16;
                }
                bool probe=(cell.choice(s)==s);
                int r=0;
                if(probe){
                    int x2=(u/512)%2,u2=x2^d^1;
                    int y2=h?(u2^b):(x2^1^d^b);
                    int t2=u2^y2;
                    r=t2==s;
                    cell.add(t2);
                    if(id==0 && hist=="001")track<<run<<','<<w<<','<<t<<','<<hist<<','
                        <<s<<','<<t2<<','<<value<<','<<cell.total()<<'\n';
                }
                hits+=r==h;requests+=probe;
                recent=recent.substr(1)+char('0'+b);
                hist=hist.substr(1)+(probe?char('0'+b):'-');
            }
            ostringstream reconstructed;
            reconstructed<<"trace3,"<<id<<','<<run++<<','<<w<<',';
            for(auto &ctx:contexts)reconstructed<<memory[ctx].choice(0)+memory[ctx].choice(1);
            for(auto &ctx:contexts)reconstructed<<','<<memory[ctx].total();
            reconstructed<<','<<requests<<','<<hits;
            getline(raw,row);
            assert(reconstructed.str()==row);
            out<<id<<','<<w<<','<<n<<','<<all<<','<<risk<<','<<both<<'\n';
        }
    }
    assert(out && track);
}

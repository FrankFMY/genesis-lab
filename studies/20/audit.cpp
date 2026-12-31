// An alternative traversal of every primary start. All records and predictions
// here are bits. Slots are addressed by absolute local visit counts.
#include <cstdint>
#include <cassert>
#include <array>
#include <fstream>
#include <iostream>
#include <sstream>
#include <string>
#include <random>
#include <algorithm>
using namespace std;
using Z=uint64_t;
struct Bin {
    int value[8]={};
    int used=0;
    int at(int slot,int fair)const{return slot<used?value[slot]:fair;}
    int tally()const{
        int d=0;
        for(int i=0;i<min(used,8);i++)d+=value[i]?1:-1;
        return d;
    }
    void put(int b){value[used++%8]=b;}
};
int prediction(int n,Z u,int index){return n?n>0:(u>>index)%2;}
int main(){
    ifstream seeds("seeds.txt"),tape("results/tape.csv");
    ofstream out("results/audit.csv");
    string row;
    getline(tape,row);
    out<<"mode,starts,epochs,proposals,matched_rows,matched_tape\n";
    for(string mode:{"KR","KS","KF"}){
        ifstream ref("results/lives_"+mode+".csv");
        getline(ref,row);
        Z seed;seeds>>seed;assert(seeds);
        mt19937_64 main_rng(seed);
        int draws=0,passed=0,logged=0;
        for(int i=0;i<512;i++){
            Z u0=main_rng(),u1=main_rng();
            mt19937_64 world(u0),motor(u1);
            Bin archive[8];
            int flip=world()%4;
            for(int j=0;j<3;j++){
                int n=0,a0=0,a1=0;
                for(int time=1;time<=4096;time++){
                    int p;
                    string trace;
                    bool watch=(mode=="KS" && !i);
                    while(true){
                        int bits=motor()%4096;
                        ++draws;
                        if(watch){
                            ostringstream os;
                            os.fill('0');os.width(3);os<<hex<<bits;
                            trace+=os.str();
                        }
                        p=bits%2;
                        int ctx=4*p+2*(bits/2%2);
                        auto channel=[&](int word,int filler){
                            int x=word%2;
                            return archive[ctx+x].at(word/2%8,filler)^x;
                        };
                        if(channel(bits/4,bits/1024%2)==channel(bits/64,bits/2048))break;
                    }
                    Z env=world();
                    int b=(env>>(8*p))&255,hidden=b%2,key=b/2%2;
                    bool interesting=(p==(i+j)%2);
                    int x=(hidden==key),z=key,y=hidden;
                    if(!interesting){
                        if(mode=="KS")z=hidden;
                        if(mode=="KF")z=b/4%2;
                        if(mode=="KR")y=b/8%2;
                    }
                    if(((flip>>p)&1)==0)y^=1;
                    int base=4*p+2*z;
                    int g=prediction(archive[base].tally()+archive[base+1].tally(),env,21);
                    int h=prediction(archive[base+x].tally(),env,22);
                    if(watch){
                        getline(tape,row);
                        string actual=to_string(j*4096+time)+","+to_string(32*p+16*z+8*x+4*y+2*g+h)+","+trace;
                        assert(row==actual);++logged;
                    }
                    if(time>2048){n+=interesting;a0+=g==y;a1+=h==y;}
                    archive[base+x].put(y);
                }
                getline(ref,row);
                string actual=to_string(i)+","+to_string(j)+","+to_string((i+j)%2)+","+
                    to_string(n)+","+to_string(a0)+","+to_string(a1);
                assert(row==actual);++passed;
            }
        }
        assert(!getline(ref,row));
        out<<mode<<",512,6291456,"<<draws<<','<<passed<<','<<logged<<'\n';
    }
    assert(out && !getline(tape,row));
    cout<<"Audit matched all 4,608 late block records and the full 12,288-round tape."<<endl;
}

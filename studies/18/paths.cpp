// Exact propagation over fixed motor tables and raw sensor maps, plus free trials.
// All time indices count completed commands. A stop at zero is possible.
// The mask of directions and H are for measurement only.
#include <array>
#include <cassert>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <random>
#include <string>
using namespace std;
using Z=uint64_t;
constexpr int T=32;
constexpr Z N=1000000;
enum Mode {RAW, NAMED, GENERAL, INDEPENDENT, CLOCK};
const char* labels[]={"raw","relative","general7","fresh","clock"};
struct Count {
    Z park=0,solved=0,open=0,openSolved=0,correct=0,both=0;
};
using Rows=array<Count,T+1>;
int put(int q,int i,int v){
    int p=i?3:1;
    return q+p*(1+v-q/p%3);
}
int response(int h,int b,int x,int u){return b^(h?u:x);}
int slot(int g,int x,int u){return (g>>(2*x+u))&1;}
int value(int w,int x,int u,int y){return (w>>(4*x+2*u+y))&1;}
template<class G> int draw3(G &rng){
    // Uniform, including for three actions and seven states via the same rejection scheme.
    Z z;do {z=rng();}while(z<1);return z%3;
}
template<class G> int draw7(G &rng){
    Z z;do {z=rng();}while(z<2);return z%7;
}
void simulate(Mode mode,Z seed,ofstream &f){
    mt19937_64 rng(seed);
    Rows a{};
    for(Z n=0;n<N;n++){
        int g=6,w=90;
        if(mode==RAW){g=rng()&15;w=rng()&255;}
        // Named cells store the response relative to the shown cue.
        int inst[9],route[9],rule[7][4];
        for(int i=0;i<9;i++){
            inst[i]=draw3(rng);
            route[i]=rng()&1;
        }
        if(mode==GENERAL)for(auto &row:rule)for(int &v:row)v=draw7(rng);
        const int h=rng()&1,b=rng()&1;
        int q=0,seen=0,parity=0;
        for(int t=0;t<=T;t++){
            int x=rng()&1, d=inst[q], path=route[q];
            if(mode==INDEPENDENT){d=draw3(rng);path=rng()&1;}
            if(mode==CLOCK){d=t<2?t:2;path=parity;}
            if(d==2){
                a[t].park++;a[t].solved+=(seen==3);
                // Counterfactual rerun of a fresh motor with only its private input changed.
                const int v=rng()&1,external=rng()&1;
                auto motor=[&](int bit){return path==h?bit:external;};
                bool effective=motor(v)!=motor(1-v);
                a[t].correct+=effective;
                a[t].both+=effective && seen==3;
                break;
            }
            a[t].open++;a[t].openSolved+=seen==3;
            if(t==T)break;
            int u=x^d;
            int y=response(h,b,x,u);
            if(mode==GENERAL)q=rule[q][2*d+(x^y)];
            else if(mode==CLOCK)parity^=x^y;
            else q=put(q,slot(g,x,u),value(w,x,u,y));
            seen|=1<<d;
        }
    }
    Count total{};
    for(int t=0;t<=T;t++){
        total.park+=a[t].park;total.solved+=a[t].solved;
        total.correct+=a[t].correct;total.both+=a[t].both;
        assert(total.park+a[t].open==N);
        f<<labels[mode]<<','<<seed<<','<<t<<','<<N<<','<<total.park<<','<<total.solved
          <<','<<a[t].openSolved+total.solved<<','<<total.correct<<','<<total.both<<'\n';
    }
    cout<<labels[mode]<<" | parked "<<total.park<<" | identified, parked and connected "<<total.both<<'\n';
}
// In a fixed world Y is determined by X and U. Under uniform encoders, only the four
// used (address,value) pairs matter. They are iid uniform on four outputs.
// Group maps by swapping two cells and independently swapping their written symbols.
int canonical(int code){
    int best=code;
    for(int s=0;s<8;s++){
        int r=0;
        for(int i=0;i<4;i++){
            int out=(code>>(2*i))&3, cell=out>>1;
            int v=(out&1)^((s>>cell)&1),newcell=cell^(s>>2);
            r|=(2*newcell+v)<<(2*i);
        }
        if(r<best)best=r;
    }return best;
}
void exact(bool named,ofstream &f){
    int multiplicity[256]={};
    if(named){
        // H=b=0 makes the observed relative bit zero in both cells.
        // Any other fixed world only relabels symbols separately in each cell.
        int code=0;
        for(int x=0;x<2;x++)for(int u=0;u<2;u++)code|=(2*(x^u))<<(2*(2*x+u));
        multiplicity[code]=1;
    }else for(int i=0;i<256;i++)++multiplicity[canonical(i)];
    Rows a{};
    Z tables=0;
    for(int code=0;code<256;code++){
        int mult=multiplicity[code];if(!mult)continue;
        int next[9][2][2];
        for(int q=0;q<9;q++)for(int d=0;d<2;d++)for(int x=0;x<2;x++){
            int id=2*x+(x^d), z=(code>>(2*id))&3;
            next[q][d][x]=put(q,z>>1,z&1);
        }
        for(int rule=0;rule<19683;rule++){
            tables+=mult;
            int p=rule,d[9];
            for(int &v:d){v=p%3;p/=3;}
            array<Z,36> curr{},out{};
            curr[0]=mult;
            Z parked=0, solved=0;
            for(int t=0;t<=T;t++){
                out.fill(0);
                for(int s=0;s<36;s++)if(curr[s]){
                    int q=s/4,mask=s%4;
                    Z weight=curr[s];
                    if(d[q]==2){parked+=weight;if(mask==3)solved+=weight;}
                    else{
                        a[t].open+=weight;if(mask==3)a[t].openSolved+=weight;
                        int seen=mask|(1<<d[q]);
                        for(int x=0;x<2;x++)out[4*next[q][d[q]][x]+seen]+=weight;
                    }
                }
                a[t].park+=parked;a[t].solved+=solved;
                parked*=2;solved*=2;
                curr=out;
            }
        }
    }
    for(int t=0;t<=T;t++){
        Z den=tables<<t;
        assert(a[t].park+a[t].open==den);
        f<<(named?"relative":"raw")<<','<<t<<','<<den<<','<<a[t].park<<','<<a[t].solved
          <<','<<a[t].solved+a[t].openSolved<<'\n';
    }
    cout<<(named?"relative":"raw")<<" | exact map-table pairs "<<tables<<'\n';
}
int main(){
    ifstream seeds("seeds.txt");
    ofstream s("results/simulation.csv"),e("results/population.csv");
    s<<"model,seed,t,n,parked,solved_parked,identified,connected,solved_connected\n";
    e<<"model,t,den,parked,solved_parked,identified\n";
    for(int i=0;i<5;i++){
        Z seed;if(!(seeds>>seed))return 2;
        simulate(Mode(i),seed,s);
    }
    exact(false,e);exact(true,e);
    e.close();s.close();if(!e||!s)return 3;
}

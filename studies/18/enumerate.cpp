// Second census. Visit every encoder and every one of the 3^9 motor instruction tables.
// For each admissible experiment test the actions directly and impose only the used
// route bits. No access to the Python counts or classification of encoders.
#include <fstream>
#include <array>
#include <cstdint>
#include <iostream>
using namespace std;
struct Table {
    int a[9]; // 0,1 take relative action. 2 parks.
};
struct Run {
    int dst[4][2][2][9]; // truth number, relative command, external cue, prior state
    void build(int g,int w){
        for(int world=0;world<4;++world)
        for(int d=0;d<2;d++)for(int x=0;x<2;x++){
            int u=x^d;
            int y=(world&1)^((world>=2)?u:x);
            int i=(g>>(x*2+u))&1;
            int v=1+((w>>(x*4+u*2+y))&1);
            for(int q=0;q<9;++q)
                dst[world][d][x][q]=i ? (v*3+q%3) : (3*(q/3)+v);
        }
    }
    template<bool faithful,bool prefix>
    int count(const Table& a,int* routeMask=nullptr,int* routeValue=nullptr)const{
        if(a.a[0]==2)return 0;
        int needs[2]={};
        for(int w=0;w<(faithful?3:4);w++){
            for(int i=0;i<(prefix?2:1);i++){
                int d=a.a[0]^i;
                int visited=0,waiting=0;
                for(int x=0;x<2;x++)waiting|=1<<dst[w][d][x][0];
                while(waiting){
                    int q=__builtin_ctz(waiting);
                    waiting&=~(1<<q);
                    visited|=1<<q;
                    // In a faithful world a first motor mismatch excludes every live world.
                    if(faithful && w<2 && w!=d){
                        if(a.a[q]!=2)return 0;
                        needs[0]|=1<<q;
                        continue;
                    }
                    if(a.a[q]!=(1-d))return 0;
                    for(int z=0;z<2;z++){
                        int j=dst[w][1-d][z][q];
                        if(a.a[j]!=2)return 0;
                        needs[w/2]|=1<<j;
                        if(prefix)waiting|=(1<<dst[w][d][z][q])&~visited;
                    }
                }
            }
        }
        if(needs[0]&needs[1])return 0;
        if(routeMask) *routeMask=needs[0]|needs[1];
        if(routeValue)*routeValue=needs[1];
        return 1<<(9-__builtin_popcount(needs[0]|needs[1]));
    }
};
int main(){
    static Table motors[19683];
    for(int id=0;id<19683;id++){
        int r=id;
        for(auto &z:motors[id].a){z=r%3;r/=3;}
    }
    ofstream out("results/enumeration.csv"),success("results/circuits.csv");
    out<<"assay,encoders,motor_tables,route_tables,free,history\n";
    success<<"assay,address,write,motor,route\n";
    uint64_t f[2]={},p[2]={};
    for(int g=0;g<16;g++)for(int w=0;w<256;w++){
        Run r;r.build(g,w);
        for(int i=0;i<19683;i++){
            const Table& a=motors[i];
            int ok[]={r.count<false,false>(a),r.count<true,false>(a)};
            for(int j=0;j<2;j++)if(ok[j]){
                f[j]+=ok[j];
                int mask=0,bits=0;
                int k=j?r.count<true,true>(a,&mask,&bits):r.count<false,true>(a,&mask,&bits);
                p[j]+=k;
                if(k)for(int t=0;t<512;t++)if((t&mask)==bits){
                    success<<(j?"faithful":"independent")<<','<<g<<','<<w<<','<<i<<','<<t<<'\n';
                }
            }
        }
    }
    for(int j=0;j<2;j++){
        out<<(j?"faithful":"independent")<<",4096,19683,512,"<<f[j]<<','<<p[j]<<'\n';
        cout<<j<<" | free "<<f[j]<<" | history "<<p[j]<<'\n';
    }
    out.close(); success.close();
    if(!out||!success)return 3;
}

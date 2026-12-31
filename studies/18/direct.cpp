// Unconditioned fixed-size follow-up. Every life counts, including those which
// become unable to pass at an early age. No local instruction reads the test.
#include <cstdint>
#include <random>
#include <fstream>
#include <iostream>
using namespace std;
struct Event {int episode,t,w,x,q,a,locked;};
constexpr int N=200000000;
int main(){
    ifstream seeds("seeds.txt");
    uint64_t raw;
    for(int i=0;i<10;++i)if(!(seeds>>raw))return 2;
    uint32_t seed=uint32_t(raw);
    mt19937 gen(seed);
    ofstream traces("results/lives.csv"),counts("results/direct.csv");
    counts<<"seed,n,passed,wrong,unreachable,pending\n";
    traces<<"life,episode,tick,H,b,X,state,code,locked\n";
    Event events[512*8];
    // Six-bit sets of acceptable final codes for each memory state.
    // 0..1 follow, 2..3 oppose, 4 and 5 park on paths 0 and 1.
    const int accept[9]={15,12,16,16,16,63,3,32,16};
    constexpr unsigned required=511-32;
    int success=0,wrong=0,lost=0,pending=0;
    for(int i=0;i<N;i++){
        int last[9]={-1,-1,-1,-1,-1,-1,-1,-1,-1};
        unsigned locked=0;
        int length=0,reason=0;
        for(int e=1;e<=512 && !reason;e++){
            int z=gen()&3,w=z<2?z:2;
            int q=0;
            for(int t=1;t<=8;t++){
                int x=gen()&1;
                if(!(locked>>q&1)){
                    uint32_t r;do{r=gen();}while(r<4);
                    int a=r%6;
                    if(a==last[q])locked|=1u<<q;
                    last[q]=a;
                }
                int a=last[q],fixed=(locked>>q)&1;
                events[length++]={e,t,w,x,q,a,fixed};
                if(fixed && !(accept[q]>>a&1)){reason=1;break;}
                if(locked&1){
                    // Once the first direction is fixed the two opposite singletons
                    // can never again be written from blank. Check this at the
                    // start of an episode with the fixed first command.
                    unsigned need=last[0]<2 ? (1u<<3|1u<<6) : (1u<<1|1u<<2);
                    if((locked&need)!=need){reason=2;break;}
                }
                if((locked&required)==required){reason=3;break;}
                if(a>=4)break;
                int u=x^(a/2);
                int y=w==2?u:x^w;
                int place=(u==x)?1:3;
                q+=place*(1+(y^x)-(q/place)%3);
            }
        }
        if(reason==1)wrong++;
        else if(reason==2)lost++;
        else if(reason==3){
            success++;
            for(int j=0;j<length;j++){
                auto v=events[j];
                traces<<i<<','<<v.episode<<','<<v.t<<','<<(v.w==2)<<','<<(v.w==1)<<','
                      <<v.x<<','<<v.q<<','<<v.a<<','<<v.locked<<'\n';
            }
        }else pending++;
    }
    counts<<seed<<','<<N<<','<<success<<','<<wrong<<','<<lost<<','<<pending<<'\n';
    cout<<"Unconditioned lives "<<N<<" | full passes "<<success<<" | pending "<<pending<<'\n';
    counts.close();traces.close();
    if(!counts||!traces)return 3;
}

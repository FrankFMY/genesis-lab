// Recompute the fixed seed in the same draw order. Separate representation of
// the cells, no accepted-code lookup chart, and check remaining reachable states.
// This is a deterministic implementation audit, not an independent extra sample.
#include <cstdint>
#include <random>
#include <fstream>
#include <iostream>
using namespace std;
struct Table {
    signed char previous[9];
    bool fixed[9];
    Table():previous{-1,-1,-1,-1,-1,-1,-1,-1,-1},fixed{}{}
    int get(int q,mt19937 &r){
        if(fixed[q])return previous[q];
        uint32_t v;
        do v=r();while(v<4);
        int cmd=v%6;
        fixed[q]=previous[q]==cmd;
        return previous[q]=cmd;
    }
    bool admissible(int l,int r,int a)const{
        if(!l&&!r)return a<4;
        if(l&&r)return a==4+(l!=r);
        if(l)return l==2?a==4:a/2==1;
        return r==1?a==4:a/2==0;
    }
};
int main(){
    ifstream seeds("seeds.txt");
    uint64_t raw;
    for(int j=0;j<10;j++)if(!(seeds>>raw))return 2;
    mt19937 rng{uint32_t(raw)};
    ofstream s("results/shadow.csv");
    s<<"life,kind,episode,frozen,reachable,missing,can_finish\n";
    int total[4]={};
    for(int i=0;i<200000000;i++){
        Table table;
        int n=0,status=0,e=0;
        while(!status&&e<512){
            ++e;
            auto draw=rng()%4;
            int l=0,r=0;
            for(int t=0;t<8;t++){
                int x=rng()%2,q=l+3*r;
                bool was=table.fixed[q];
                int a=table.get(q,rng);
                if(!was&&table.fixed[q]){
                    if(!table.admissible(l,r,a)){status=1;break;}
                    n++;
                    if(q==0){
                        int unit=a/2==0?3:1;
                        if(!table.fixed[unit]||!table.fixed[2*unit]){status=2;break;}
                    }
                    if(n==8){status=3;break;}
                }
                if(a>=4)break;
                int u=a<2?x:1-x;
                int y=draw<2?(x^int(draw)):u;
                if(u==x)l=1+(x^y);else r=1+(x^y);
            }
        }
        total[status]++;
        if(status==0||status==3){
            // Over-approximate all possible future visits by allowing all
            // three instructions at any still-unfrozen address.
            int reach=0,mask=0;
            for(int j=0;j<9;++j)if(table.fixed[j])mask|=1<<j;
            for(int w=0;w<3;++w){
                int frontier=1,used=0;
                for(int t=0;t<8&&frontier;t++){
                    int next=0;
                    for(int j=0;j<9;j++)if(frontier>>j&1){
                        for(int d=0;d<2;d++)if(!table.fixed[j]||table.previous[j]/2==d){
                            int response=w<2?w:d;
                            int to=d==0?3*(j/3)+1+response:j%3+3*(1+response);
                            next|=1<<to;
                        }
                    }
                    used|=frontier;frontier=next&~used;
                }
                reach|=used;
            }
            int absent=479&~mask;
            s<<i<<','<<(status?"pass":"limit")<<','<<e<<','<<mask<<','<<reach<<','<<absent<<','<<((absent&~reach)==0)<<'\n';
        }
    }
    cout<<"Limit, wrong, inaccessible and complete counts";
    for(int v:total)cout<<' '<<v;
    cout<<'\n';
    s.close();if(!s)return 3;
}

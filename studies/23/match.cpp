#include "match.hpp"
constexpr int T=32768;
struct Spec{
    string mode;
    Kind how=inhibit;
    int mix=2,omit=-1;
};
struct Files{
    ofstream s{"results/match.csv"},life{"results/match_starts.csv"},log{"results/match_tape.csv"},
             probe{"results/match_frozen.csv"},cur{"results/match_bins.csv"},tw{"results/match_twin.csv"},
             cells{"results/match_cells.csv"};
    Files(){
        s<<"mode,conflict,"<<fields;life<<"id,conflict,"<<fields;
        cur<<"conflict,end,"<<fields;log<<"start,packed\n";
        probe<<"mode,conflict,n,W6,E6,N6\n";
        tw<<"mode,n,actions,records\n";
        cells<<"mode,conflict,motor,msg,n\n";
    }
};
static unsigned char twin[N][T];
template<int B>void run(Spec spec,Files &o){
    auto m=spec.mode;
    bool mainrun=m=="main",pooled=m=="pooled",sham=m=="sham",
        noise=m=="noise",recode=m=="recode",blocked=m=="blocked",decoy=m=="decoy",
        mirror=m=="mirror",remap=m=="remap";
    RNG root=master(6);
    Stats sum[2],bin[2][16];
    Triple frozen[2]{};
    int same=0,records=0,cells[2][3][8]={};
    for(int id=0;id<N;id++){
        RNG cfg(root()),world(root()),act(root());
        Layout dev(cfg);Units<B> learner;Stats local[2];
        if(remap)for(int a=0;a<3;a++)dev.code[a]^=a+3;
        int h=0;
        for(int t=1;t<=T;t++){
            while(t>(1<<h))++h;
            Episode r(world);
            int d=r.b!=r.c,adr=pooled?0:((2*r.b+r.c)^dev.mask);
            int a=spec.how==informed?dev.button(d?0:2):learner.pick(adr,act,spec.how);
            int k=dev.role[a];
            int x=k==0?r.w:k==1?r.e:r.n;
            if(noise&&!k)x=r.dummy;
            if(recode&&!k)x^=1;
            int ans=k==2||!d||blocked?r.b:x;
            int other=k==2?r.n:r.other;
            int j=r.mark,z=r.refresh;
            if(k==1&&d)z=x^(sham?r.private_noise:j);
            if(k==2&&r.mix<spec.mix)z=x^j;
            int raw=4*x+2*j+z;
            int msg=project(raw^dev.code[a],spec.omit);
            learner.trace[adr][a].put(msg);
            // Alternative hidden worlds for exactly the same observation paths.
            int truth=d&&decoy?r.dummy:d&&mirror?1-r.s:r.s;
            auto add=[&](Stats &out){out.add(k,r.b,ans,truth,other==r.t);};
            if(mainrun){
                twin[id][t-1]=8*a+msg;
                if(id==0){
                    if(t%128==1)o.log<<t<<',';
                    o.log<<char('A'+8*a+msg);
                    if(!(t%128))o.log<<'\n';
                }
                add(bin[d][h]);
            }
            same+=twin[id][t-1]/8==a;records+=twin[id][t-1]%8==msg;
            if(t>T/2){add(sum[d]);add(local[d]);cells[d][k][raw]++;}
        }
        if(mainrun)for(int d:{0,1}){o.life<<id<<','<<d<<',';local[d].emit(o.life);}
        if(spec.how==inhibit||spec.how==excite)for(int j=0;j<4;j++){
            auto z=learner.peaks(pooled?0:(j^dev.mask),spec.how==excite);
            for(int a=0;a<3;a++)frozen[(j/2)^(j%2)][dev.role[a]]+=z[a];
        }
    }
    o.tw<<m<<','<<N*T<<','<<same<<','<<records<<'\n';
    cout<<m;
    for(int d:{0,1}){
        auto &r=sum[d];o.s<<m<<','<<d<<',';r.emit(o.s);
        if(mainrun)for(int h=0;h<16;h++){o.cur<<d<<','<<(1<<h)<<',';bin[d][h].emit(o.cur);}
        if(spec.how==inhibit||spec.how==excite){
            o.probe<<m<<','<<d<<','<<2*N;
            for(int w:frozen[d])o.probe<<','<<w;
            o.probe<<'\n';
        }
        for(int k=0;k<3;k++)for(int x=0;x<8;x++)
            o.cells<<m<<','<<d<<','<<k<<','<<x<<','<<cells[d][k][x]<<'\n';
        cout<<" W "<<double(r.count[0])/r.n<<" N "<<double(r.count[2])/r.n;
    }
    cout<<" joint "<<double(sum[0].right+sum[0].other+sum[1].right+sum[1].other)/(N*T)<<endl;
}
int main(){
    Files out;
    for(Spec spec:initializer_list<Spec>{{"main"},{"excite",excite},{"literal",literal},{"fair",uniform_choice},
            {"informed",informed},{"no_J",inhibit,2,1},{"no_X",inhibit,2,2},{"no_Z",inhibit,2,0},
            {"sham"},{"pooled"},{"remap"},{"blocked"},{"noise"},{"recode"},{"decoy"},{"mirror"},
            {"mix0",inhibit,0},{"mix1",inhibit,1},{"mix3",inhibit,3},{"mix4",inhibit,4},{"mix8",inhibit,8}}){
        if(spec.omit<0)run<8>(spec,out);else run<4>(spec,out);
    }
    assert(out.s&&out.life&&out.cur&&out.log&&out.tw&&out.cells&&out.probe);
}

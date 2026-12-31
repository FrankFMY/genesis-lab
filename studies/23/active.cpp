#include "match.hpp"
constexpr int T=32768;
struct Switches{
    Bank<8,256> q[4][3][2];
    int vote(int j,int a,bool excite_test)const{
        int u=q[j][a][0].weight(),v=q[j][a][1].weight();
        return u==v?3:6*((v>u)==excite_test);
    }
    int pick(int j,int a,bool excite_test,RNG &g)const{
        if(!draw(g,4))return draw(g,2);
        return int(draw(g,6)<vote(j,a,excite_test));
    }
};
// Couple two latent worlds through identical potential first reports.
// On agreement, W=E has identical posterior in the two worlds.
// When E=B and W differs, the swapped posterior P(S'=B) is 5/6.
int alternate(const Episode &r,int six,int eight){
    if(r.b!=r.c)return r.e^(eight>=5);
    if(r.e==r.w)return r.s;
    return r.b^int(r.e==r.b&&six==0);
}
struct Count{
    int n=0,v[3]={},act[3]={},prior=0,right=0,reverse=0,other=0,fixes=0,harm=0;
    void add(int k,int a,int guess,int extra,const Episode &r,int alt){
        n++;v[k]++;act[k]+=a;prior+=r.b==r.s;
        right+=guess==r.s;reverse+=guess==alt;other+=extra==r.t;
        fixes+=r.b!=r.s&&guess==r.s;harm+=r.b==r.s&&guess!=r.s;
    }
    void emit(ostream &o)const{
        o<<n;
        for(int x:v)o<<','<<x;
        for(int x:act)o<<','<<x;
        o<<','<<prior<<','<<right<<','<<reverse<<','<<other<<','<<fixes<<','<<harm<<'\n';
    }
};
static unsigned char baseline[N][T];
int main(){
    ofstream s("results/active.csv"),life("results/active_starts.csv"),f("results/active_frozen.csv"),
             l("results/active_tape.csv"),couple("results/active_twin.csv"),bins("results/active_bins.csv");
    const string fields="n,W,E,N,test_W,test_E,test_N,prior,right,reverse,other,fixes,harm\n";
    s<<"mode,conflict,"<<fields;life<<"mode,id,conflict,"<<fields;
    bins<<"conflict,end,"<<fields;f<<"mode,conflict,n,W6,E6,N6,test_W6,test_E6,test_N6\n";
    l<<"start,packed\n";couple<<"mode,n,actions,tests,records\n";
    for(string m:{"minus_plus","minus_minus","plus_plus","plus_minus","on","off","disconnected","random_test",
                  "random_contact","cut","early","early_swapped","early_off","early_swap_off","cached"}){
        bool mainrun=m=="minus_plus",positive=m=="plus_plus"||m=="plus_minus",
             excite_test=m!="minus_minus"&&m!="plus_minus",random_contact=m=="random_contact",
             detached=m=="disconnected",cut=m=="cut",always=m=="on",random_test=m=="random_test",
             off=m=="off"||m=="early_off"||m=="early_swap_off",
             pilot=m.substr(0,5)=="early"||m=="cached",
             swapped=m=="early_swapped"||m=="early_swap_off",cached=m=="cached";
        auto root=master(7);
        Count sum[2],bin[2][16];
        int same=0,tests=0,records=0;
        Triple frozen[2]{},active[2]{};
        for(int id=0;id<N;id++){
            RNG cfg(root()),world(root()),act(root()),op(root()),other(root());
            Layout dev(cfg);int live=draw(cfg,2);
            Units<8> contact;Switches probe;Count local[2];
            int h=0;
            for(int t=1;t<=T;t++){
                while(t>(1<<h))++h;
                Episode r(world);
                int six=draw(other,6),eight=draw(other,8);
                int d=r.b!=r.c,adr=(2*r.b+r.c)^dev.mask;
                int a=contact.pick(adr,act,random_contact?uniform_choice:positive?excite:inhibit);
                int k=dev.role[a],x=k==0?r.w:k==1?r.e:r.n;
                int guess=d&&k!=2?x:r.b,extra=k==2?x:r.other;
                // Both predictions are now final. Neither code below gets to revise them.
                int motor=always?live:off?1-live:random_test?draw(op,2):probe.pick(adr,a,excite_test,op);
                bool on=motor==live;
                int mark=on&&!detached?r.mark:r.private_noise;
                auto second=[&](int toggle){
                    if(k==2)return r.mix<2?x^toggle:r.refresh;
                    if(!d)return r.refresh;
                    // A calibration episode starts after commitment. Its local
                    // outgoing lines are clamped before a first response.
                    if(pilot)return (!cached&&k==int(!swapped))?toggle:r.refresh;
                    return k==1?x^toggle:r.refresh;
                };
                int msg=(4*x+2*r.mark+second(mark))^dev.code[a];
                int silent=(4*x+2*r.mark+second(r.private_noise))^dev.code[a];
                probe.q[adr][a][motor].put(msg);
                contact.trace[adr][a].put(cut?silent:msg);
                int alt=alternate(r,six,eight);
                int key=16*a+8*motor+msg;
                if(mainrun){
                    baseline[id][t-1]=key;
                    if(!id){
                        if(t%128==1)l<<t<<',';
                        l<<char('A'+key);
                        if(t%128==0)l<<'\n';
                    }
                }
                int old=baseline[id][t-1];
                same+=a==old/16;tests+=motor==old/8%2;records+=msg==old%8;
                auto add=[&](Count &o){o.add(k,on,guess,extra,r,alt);};
                if(mainrun)add(bin[d][h]);
                if(t>T/2){add(sum[d]);add(local[d]);}
            }
            if(mainrun||m=="off"||m=="early"||m=="early_swapped")for(int d:{0,1}){
                life<<m<<','<<id<<','<<d<<',';local[d].emit(life);
            }
            if(!random_contact&&!random_test&&!always&&!off)for(int j=0;j<4;j++){
                int adr=j^dev.mask,d=(j/2)^(j%2);
                auto w=contact.peaks(adr,positive);
                for(int a=0;a<3;a++){
                    int z=probe.vote(adr,a,excite_test);
                    frozen[d][dev.role[a]]+=w[a];
                    active[d][dev.role[a]]+=live?z:6-z;
                }
            }
        }
        cout<<m;
        for(int d:{0,1}){
            auto &o=sum[d];s<<m<<','<<d<<',';o.emit(s);
            if(mainrun)for(int h=0;h<16;h++){
                bins<<d<<','<<(1<<h)<<',';bin[d][h].emit(bins);
            }
            if(!random_contact&&!random_test&&!always&&!off){
                f<<m<<','<<d<<','<<N*2;
                for(int w:frozen[d])f<<','<<w;
                for(int w:active[d])f<<','<<w;
                f<<'\n';
            }
            if(d)for(int k=0;k<3;k++)cout<<" "<<double(o.v[k])/o.n<<"/"<<double(o.act[k])/o.v[k];
        }
        couple<<m<<','<<N*T<<','<<same<<','<<tests<<','<<records<<'\n';
        int u=sum[0].other+sum[1].other;
        cout<<" truth "<<double(sum[0].right+sum[1].right+u)/(N*T)
            <<" twin "<<double(sum[0].reverse+sum[1].reverse+u)/(N*T)<<endl;
    }
    assert(s&&life&&bins&&couple&&l&&f);
}

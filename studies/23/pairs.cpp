#include "coincidence.hpp"
constexpr int T=2048;
struct Stats{
    int n=0,w=0,agree=0,wa=0,conflict=0,wconf=0,prior=0,right=0,fixes=0,harm=0,mut=0;
    void add(bool fresh,int s,int b,int c,int x,int xp,int guess){
        ++n;w+=fresh;agree+=x==b;wa+=fresh&&x==b;
        conflict+=b!=c;wconf+=fresh&&b!=c;prior+=b==s;right+=guess==s;
        fixes+=b!=s&&guess==s;harm+=b==s&&guess!=s;mut+=x!=xp;
    }
    void emit(ostream &o)const{
        o<<n<<','<<w<<','<<agree<<','<<wa<<','<<conflict<<','<<wconf<<','<<prior
         <<','<<right<<','<<fixes<<','<<harm<<','<<mut<<'\n';
    }
};
int main(){
    ofstream s("results/pairs.csv"),cur("results/pairs_bins.csv"),life("results/pairs_starts.csv"),
        log("results/pairs_history.csv"),p("results/paired.csv");
    const string fields="n,W,agree,W_agree,conflict,W_conflict,prior,right,fixes,harm,mutations\n";
    s<<"mode,block,"<<fields;cur<<"block,end,"<<fields;
    life<<"mode,id,w0,w1,w2,right,prior,fixes,harm\n";
    log<<"step,action,record,side,B,C,X,X2,S,guess\n";
    p<<"mode,n,identical_actions,identical_records\n";
    static unsigned char twin[N][3*T];
    for(string m:{"main","fair","literal","passive","one","cached","redraw","shaking","jam","noise","blocked","recode","upstream","unstable_echo","perfect_copy"}){
        bool mainrun=m=="main",lit=m=="literal";
        RNG rng=master(lit?4:3);
        Stats all[3],bin[3][12];
        int requests=0,hits=0,same=0,rec=0;
        for(int id=0;id<N;id++){
            RNG cfg(rng()),world(rng()),act(rng());
            int mot=draw(cfg,2);
            int code[2]={draw(cfg,4),draw(cfg,4)};
            Bank<4> q[2];
            Stats local[3];
            for(int j=0;j<3;j++){
                int k=0;
                for(int t=1;t<=T;t++){
                    while(t>(1<<k))++k;
                    U v=world();
                    int truth=v&1,b=truth^int(((v>>1)&3)==0),c=truth^int(((v>>3)&3)==0);
                    int w=truth^int(((v>>5)&3)==0),w2=truth^int(((v>>7)&3)==0);
                    int selector=draw(world,5);
                    int e=selector==0?b:selector==1?c:int((v>>9)&1);
                    bool flip=selector==0||(selector==1&&m!="one");
                    int e2=e^int(flip);
                    if(m=="passive"||m=="cached")e2=e;
                    if(m=="jam")e=e2=0;
                    if(m=="unstable_echo")e2=1-e;
                    if(m=="perfect_copy"){e=b;e2=1-b;}
                    if(m=="noise")w=(v>>10)&1;
                    if(m=="upstream")w=b;
                    if(m=="recode")w^=1;
                    if(m=="shaking")w2=(v>>11)&1;
                    else if(m!="redraw")w2=w;
                    int a=m=="fair"?draw(act,2):choose(q,act,lit);
                    int side=a^mot^int(j==1);
                    int x=side?e:w;
                    // Commit before the intervention. Only the two readings enter q.
                    int guess=m=="blocked"?b:(b==c?b:x);
                    int xp=side?e2:w2;
                    int msg=(2*x+xp)^code[a];q[a].put(msg);
                    int step=j*T+t-1;
                    if(mainrun){
                        twin[id][step]=4*a+msg;
                        if(!id)log<<step<<','<<a<<','<<msg<<','<<side<<','<<b<<','<<c<<','<<x<<','<<xp<<','<<truth<<','<<guess<<'\n';
                    }
                    same+=twin[id][step]/4==a;rec+=twin[id][step]%4==msg;
                    auto add=[&](Stats &o){o.add(side==0,truth,b,c,x,xp,guess);};
                    if(mainrun)add(bin[j][k]);
                    if(t>T/2){add(all[j]);add(local[j]);}
                }
            }
            life<<m<<','<<id;
            int h=0,u=0,f=0,d=0;
            for(auto &r:local){life<<','<<r.w;requests+=r.w;h+=r.right;u+=r.prior;f+=r.fixes;d+=r.harm;}
            hits+=h;life<<','<<h<<','<<u<<','<<f<<','<<d<<'\n';
        }
        for(int j=0;j<3;j++){
            s<<m<<','<<j<<',';all[j].emit(s);
            if(mainrun)for(int k=0;k<12;k++){cur<<j<<','<<(1<<k)<<',';bin[j][k].emit(cur);}
        }
        double n=N*3*(T/2);
        p<<m<<','<<N*3*T<<','<<same<<','<<rec<<'\n';
        cout<<m<<" W "<<requests/n<<" right "<<hits/n<<endl;
    }
    assert(s&&cur&&life&&log&&p);
}

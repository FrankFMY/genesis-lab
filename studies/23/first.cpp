#include "coincidence.hpp"
constexpr int T=2048;
struct Stats{
    int n=0,w=0,agree=0,wa=0,right=0,prior=0,change=0,fixes=0;
    void add(bool fresh,bool same,int u,int b,int s){
        ++n;w+=fresh;agree+=same;wa+=fresh&&same;
        right+=u==s;prior+=b==s;change+=u!=b;fixes+=(u!=b&&u==s);
    }
    void emit(ostream &o)const{
        o<<n<<','<<w<<','<<agree<<','<<wa<<','<<right<<','<<prior<<','<<change<<','<<fixes<<'\n';
    }
};
int main(){
    ofstream s("results/first.csv"),cur("results/first_bins.csv"),
             life("results/first_starts.csv"),log("results/first_history.csv");
    const string fields="n,W,agree,W_agree,right,prior,changes,fixes\n";
    s<<"mode,block,"<<fields;cur<<"block,end,"<<fields;
    life<<"mode,id,w0,w1,closed,w3,right,prior\n";
    log<<"step,action,record,side,B,X,Y,S,guess\n";
    static unsigned char twin[N][4*T];
    for(string m:{"main","fair","literal","no_y","noise_y","copy_y","perfect_echo","blocked","no_b","inverted_w","perfect_y"}){
        bool mainrun=m=="main",lit=m=="literal",block=m=="blocked";
        RNG rng=master(lit?2:1);
        Stats all[4],bins[4][12];
        int requests=0,hits=0;
        for(int id=0;id<N;id++){
            RNG cfg(rng()),world(rng()),act(rng()),tie(rng());
            int mot=draw(cfg,2),bcode=draw(cfg,2),ycode=draw(cfg,2);
            int xcode[]={draw(cfg,2),draw(cfg,2)};
            Bank<8> full[2];Bank<4> pairs[2];
            Stats local[4];
            for(int j=0;j<4;j++){
                int k=0;
                for(int t=1;t<=T;t++){
                    while(t>(1<<k))++k;
                    U v=world();
                    int truth=v&1,b=truth^int(((v>>1)&3)==0);
                    int w=truth^int(((v>>3)&7)==0);
                    int e=b^int(((v>>6)&15)>=11),e2=b^int(((v>>10)&15)>=11);
                    int y=truth^int(((v>>14)&3)==0);
                    if(m=="noise_y")y=(v>>16)&1;
                    if(m=="copy_y")y=b;
                    if(m=="perfect_y")y=truth;
                    if(m=="perfect_echo")e=e2=b;
                    if(m=="inverted_w")w^=1;
                    int a=m=="fair"?draw(act,2):(m=="no_y"||m=="no_b")?choose(pairs,act):choose(full,act,lit);
                    int side=a^mot^int(j==1||j==2);
                    int x=side?e:j==2?e2:w;
                    int key=2*(b^bcode)+(x^xcode[a]);
                    int u=full[a].c[2*key],l=full[a].c[2*key+1];
                    int guess=(u==l?draw(tie,2):int(l>u))^ycode;
                    if(block||m=="no_y")guess=b;
                    int msg=2*key+(y^ycode);
                    if(m!="no_y")full[a].put(msg);
                    if(m=="no_y")pairs[a].put(key);
                    if(m=="no_b")pairs[a].put(msg%4);
                    int stage=j*T+t-1;
                    if(mainrun){
                        twin[id][stage]=8*a+msg;
                        if(!id)log<<stage<<','<<a<<','<<msg<<','<<side<<','<<b<<','<<x<<','<<y<<','<<truth<<','<<guess<<'\n';
                    }
                    if(block)assert(twin[id][stage]==8*a+msg);
                    auto add=[&](Stats &o){o.add(side==0,b==x,guess,b,truth);};
                    if(mainrun)add(bins[j][k]);
                    if(t>T/2){add(all[j]);add(local[j]);}
                }
            }
            life<<m<<','<<id;
            int h=0,p=0;
            for(int j=0;j<4;j++){
                auto &r=local[j];life<<','<<r.w;
                if(j!=2){h+=r.right;p+=r.prior;requests+=r.w;}
            }
            hits+=h;life<<','<<h<<','<<p<<'\n';
        }
        for(int j=0;j<4;j++){
            s<<m<<','<<j<<',';all[j].emit(s);
            if(mainrun)for(int k=0;k<12;k++){cur<<j<<','<<(1<<k)<<',';bins[j][k].emit(cur);}
        }
        double n=N*3*(T/2);
        cout<<m<<" W "<<requests/n<<" right "<<hits/n<<endl;
    }
    assert(s&&cur&&life&&log);
}

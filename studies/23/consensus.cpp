#include "selector.hpp"
constexpr int T=8192;
struct Score:Stats{
    int rival=0,adopt=0,echoes=0,checks=0,writes=0,twinned=0;
    void add(int k,int b,int x,int z,int pred,int out,int s,bool extra,int fake_s){
        Stats::add(k,b,out,s,extra);
        if(k!=2){
            ++checks;echoes+=b==x;
            if(x!=b){++rival;adopt+=out==x;}
            writes+=pred==z;
        }
        twinned+=out==fake_s;
    }
    void emit(ostream &o)const{
        o<<n;
        for(int v:count)o<<','<<v;
        o<<','<<prior<<','<<right<<','<<other<<','<<fixes<<','<<harm<<','<<checks
         <<','<<echoes<<','<<rival<<','<<adopt<<','<<writes<<','<<twinned<<'\n';
    }
};
int main(){
    ofstream s("results/consensus.csv"),life("results/consensus_starts.csv"),trace("results/consensus_tape.csv"),
        twins("results/consensus_twin.csv"),bins("results/consensus_bins.csv");
    const string cols="n,W,E,N,prior,right,other,fixes,harm,checks,echoes,contradictions,adopt,matched_Z,shadow_right\n";
    s<<"mode,stage,weak,"<<cols;
    life<<"id,weak,w0,w1,w2,right,prior,fixes,harm,other,shadow,uniform\n";
    trace<<"start,packed\n";
    twins<<"mode,n,actions,records\n";bins<<"stage,weak,end,"<<cols;
    static unsigned char twin[N][6*T];static int fair[N][2];
    for(string m:{"fair","main","pooled","no_context","persistent","jam","blocked","accept","noise_z",
                  "inverted","synthetic","all_W","all_E","all_N","informed","aligned_fake"}){
        bool mainrun=m=="main",uniform=m=="fair",pool=m=="pooled",common=m=="no_context",
            persistent=m=="persistent",jam=m=="jam",blocked=m=="blocked",accept=m=="accept",
            noisy=m=="noise_z",invert=m=="inverted",synthetic=m=="synthetic",aligned=m=="aligned_fake";
        int forced=m=="all_W"?0:m=="all_E"?1:m=="all_N"?2:m=="informed"?3:-1;
        RNG root=master(8);
        Score sum[3][2],bin[3][2][14];
        int same=0,records=0;
        for(int id=0;id<N;id++){
            RNG cfg(root()),world(root()),act(root()),tie(root());
            Device dev(cfg);Readout<256> agent;Score local[3][2];
            for(int j=0;j<3;j++){
                int h=0;
                for(int t=1;t<=T;t++){
                    while(t>(1<<h))++h;
                    for(int ctx=0;ctx<2;ctx++){
                        int weak=ctx^(id%2)^int(j==1);
                        U v=world();
                        int b=v&1,err=weak?2:1,noise=weak?1:2;
                        // B is fair. Draw the old fact conditional on B. In the
                        // synthetic world the private generator uses a fresh latent
                        // sign with this law while the external fact is independent given B.
                        int latent=b^int(int((v>>1)&7)<err);
                        int shadow=b^int(int((v>>4)&7)<err);
                        int truth=synthetic?shadow:latent;
                        int target=(v>>7)&1,blank=(v>>8)&1;
                        int adr=(2*ctx+b)^dev.mask;
                        if(pool)adr&=2;
                        if(common)adr&=1;
                        int a=uniform?draw(act,3):forced>=0?dev.button(forced==3?(weak?0:2):forced):agent.pick(adr,act);
                        int role=dev.role[a],x,z;
                        if(!role){
                            x=latent^int(int((v>>9)&7)<noise);
                            z=latent^int(int((v>>12)&7)<noise);
                            if(invert){x^=1;z^=1;}
                            if(aligned){x=(v>>27)&1;z=x;}
                        }else if(role==1){
                            x=b^int(((v>>15)&15)>=11);
                            z=persistent?x:b^int(((v>>19)&15)>=11);
                            if(jam)x=z=0;
                        }else{
                            x=target^int(((v>>23)&3)==0);
                            z=target^int(((v>>25)&3)==0);
                        }
                        if(noisy)z=(v>>28)&1;
                        int key=2*(x^(dev.code[a]/2));auto &q=agent.cell[adr][a];
                        int u=q.c[key],w=q.c[key+1];
                        int pred=(w==u?draw(tie,2):int(w>u))^(dev.code[a]%2);
                        // Commit both destinations before receiving the second response.
                        int out=role==2||blocked?b:accept?x:pred;
                        int extra=role==2?pred:blank;
                        int msg=key+(z^(dev.code[a]%2));q.put(msg);
                        int step=2*(j*T+t-1)+ctx,code=4*a+msg;
                        if(mainrun){
                            twin[id][step]=code;
                            if(!id){
                                if(!(step%128))trace<<step<<',';
                                trace<<char('A'+2*code+pred);
                                if(step%128==127)trace<<'\n';
                            }
                        }
                        same+=a==twin[id][step]/4;records+=msg==twin[id][step]%4;
                        auto add=[&](Score &o){o.add(role,b,x,z,pred,out,truth,extra==target,shadow);};
                        if(mainrun)add(bin[j][weak][h]);
                        if(t>T/2){add(sum[j][weak]);add(local[j][weak]);}
                    }
                }
            }
            if(uniform)for(int w:{0,1})for(int j=0;j<3;j++)fair[id][w]+=local[j][w].right;
            if(mainrun)for(int w:{0,1}){
                life<<id<<','<<w;
                int right=0,prior=0,fixes=0,harm=0,other=0,shadow=0;
                for(int j=0;j<3;j++){
                    auto &r=local[j][w];life<<','<<r.count[0];
                    right+=r.right;prior+=r.prior;fixes+=r.fixes;harm+=r.harm;other+=r.other;shadow+=r.twinned;
                }
                life<<','<<right<<','<<prior<<','<<fixes<<','<<harm<<','<<other<<','<<shadow<<','<<fair[id][w]<<'\n';
            }
        }
        if(!uniform)twins<<m<<','<<N*6*T<<','<<same<<','<<records<<'\n';
        cout<<m;
        for(int weak:{0,1}){
            int n=0,ch=0,nw=0,right=0,fix=0,bad=0;
            for(int j=0;j<3;j++){
                auto &r=sum[j][weak];
                s<<m<<','<<j<<','<<weak<<',';r.emit(s);
                if(mainrun)for(int h=0;h<14;h++){
                    bins<<j<<','<<weak<<','<<(1<<h)<<',';bin[j][weak][h].emit(bins);
                }
                n+=r.n;ch+=r.count[0];nw+=r.count[2];right+=r.right;fix+=r.fixes;bad+=r.harm;
            }
            cout<<" W "<<double(ch)/n<<" N "<<double(nw)/n<<" acc "<<double(right)/n<<" "<<fix<<"-"<<bad;
        }
        cout<<endl;
    }
    assert(s&&life&&bins&&twins&&trace);
}

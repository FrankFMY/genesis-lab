// Online experience. Only cue and the actor's past local tables enter choice.
#include "base.hpp"
constexpr int M=64,T=2048;
struct Trace{
    int freq[48]={},slot[M]={},n=0,square=0;
    void put(int u){
        int &s=slot[n%M];
        if(n>=M){square-=2*freq[s]-1;--freq[s];}
        s=u;square+=2*freq[u]+1;++freq[u];++n;
    }
    int mass(int base)const{
        int k=min(M,n);
        return base*square+M*M-k*k;
    }
    int read(RNG &g,int base)const{
        int i=draw(g,M);
        return i<n?slot[i]:draw(g,base);
    }
};
struct Actor{
    Trace q[2][3];
    int choose(int cue,RNG &g,int base,bool literal,bool fair)const{
        if(fair)return draw(g,3);
        if(literal)for(;;){
            int a=draw(g,3),v=q[cue][a].read(g,base);
            if(q[cue][a].read(g,base)==v)return a;
        }
        int a=q[cue][0].mass(base),b=q[cue][1].mass(base),c=q[cue][2].mass(base);
        int r=draw(g,a+b+c);
        return (r>=a)+(r>=a+b);
    }
};
struct Stats{
    int count=0,x[3]={},hit=0,keep=0,ask=0;
    void add(int a,bool ok,int topic,bool stored){
        ++count;++x[a];hit+=ok;ask+=topic==0;keep+=stored;
    }
    void emit(ostream &o)const{
        o<<count<<','<<x[0]<<','<<x[1]<<','<<x[2]<<','<<hit<<','<<ask<<','<<keep;
    }
};
struct Spec{string name;int seed;Row weights={4,2,1};int numerator=4;};
int main(){
    ofstream s("results/timing.csv"),curve("results/transients.csv"),
             life("results/starts.csv"),trace("results/history.csv"),pairs("results/coupled.csv");
    s<<"mode,seed,block,side,n,P,N,R,hits,asks_P,survive_P\n";
    life<<"mode,id,p0,p1,p2,late,closed,hits,late_hits\n";
    curve<<"block,side,end,n,P,N,R,hits,asks_P,survive_P\n";
    trace<<"t,button,symbol,role\n";
    pairs<<"mode,same_decisions,same_records\n";
    static unsigned char twin[N][8*T];
    for(auto spec:initializer_list<Spec>{
        {"main",1},{"denied",1},{"fair",2},{"final",3},{"blind_y",4},{"blind_z",5},
        {"broken",6},{"obsolete",7,{0,4,3}},{"archive",8,{4,1,2}},{"low",9,{4,2,1},1},
        {"half",10,{4,2,1},2},{"high",11,{4,2,1},3},{"literal",12},{"stuck",13},
        {"indifferent",14,{1,1,1}}}){
        auto m=spec.name;
        RNG seeds=master(spec.seed);
        bool literal=m=="literal",mainrun=m=="main",denied=m=="denied",fair=m=="fair",
             broken=m=="broken",last=m=="final",ny=m=="blind_y",nz=m=="blind_z",stuck=m=="stuck";
        int base=(ny||nz)?12:48;
        Stats all[4][2],bin[4][2][12];
        int same=0,records=0;
        for(int id=0;id<N;id++){
            RNG config(seeds()),env(seeds()),act(seeds());
            auto buttons=perm<3>(config),jcode=perm<3>(config);
            Code z[3],y[3];
            for(int j=0;j<3;j++){z[j]=perm<4>(config);y[j]=perm<4>(config);}
            Actor net;
            Stats local[4][2];
            for(int b=0;b<4;b++){
                int k=0;
                for(int t=1;t<=T;t++){
                    while(t>(1<<k))++k;
                    for(int cue=0;cue<2;cue++){
                        // side 0 is the higher-risk cue (previous side in the closed block).
                        int side=cue^(id%2)^int(b==1||b==2);
                        U u=env();Row truth{int(u&3),int((u>>2)&3),int((u>>4)&3)};
                        int ordinary=truth[0],archive=truth[2],fresh=truth[1];
                        // Only the ordinary record is currently accessible to the reader.
                        int a=net.choose(cue,act,base,literal,fair);
                        int selected=buttons[a];
                        int copied=Row{ordinary,fresh,archive}[selected];
                        bool lost=side==0&&b!=2&&int((u>>6)&3)<spec.numerator;
                        if(lost)ordinary=-1;
                        int j=topic(env,spec.weights);
                        int noise=(u>>8)&3;
                        int plain=j==0&&ordinary>=0?ordinary:noise;
                        int available=(j==selected&&!broken)?copied:plain;
                        if(stuck&&j==0&&selected==0)available=0;
                        int used=denied?plain:available;
                        // All ordinary records are gone by the final observation.
                        ordinary=-1;
                        int post=(j==selected)?copied:noise;
                        int r=z[j][last?post:available],v=y[j][truth[j]],key=jcode[j];
                        int record=ny?4*key+r:nz?4*key+v:16*key+4*r+v;
                        net.q[cue][a].put(record);
                        int step=2*(b*T+t-1)+cue;
                        if(mainrun){
                            twin[id][step]=48*a+record;
                            if(!id)trace<<step<<','<<a<<','<<record<<','<<selected<<'\n';
                        }
                        if(denied){
                            same+=twin[id][step]/48==a;
                            records+=twin[id][step]%48==record;
                        }
                        bool kept=!lost||(selected==0&&!broken&&!denied&&!stuck);
                        auto tally=[&](Stats &o){o.add(selected,used==truth[j],j,kept);};
                        if(mainrun)tally(bin[b][side][k]);
                        if(t>T/2){tally(all[b][side]);tally(local[b][side]);}
                    }
                }
            }
            life<<m<<','<<id;
            int late=0,hit=0,safe=0;
            for(int b:{0,1,3}){
                life<<','<<local[b][0].x[0]-local[b][1].x[0];
                late+=local[b][1].x[0];hit+=local[b][0].hit;safe+=local[b][1].hit;
            }
            life<<','<<late<<','<<local[2][0].x[0]+local[2][1].x[0]<<','<<hit<<','<<safe<<'\n';
        }
        int hi=0,lo=0,hits=0;
        for(int b=0;b<4;b++)for(int l=0;l<2;l++){
            s<<m<<','<<spec.seed<<','<<b<<','<<l<<',';all[b][l].emit(s);s<<'\n';
            if(mainrun)for(int k=0;k<12;k++){
                curve<<b<<','<<l<<','<<(1<<k)<<',';bin[b][l][k].emit(curve);curve<<'\n';
            }
            if(b!=2){
                if(l)lo+=all[b][l].x[0];
                else {hi+=all[b][l].x[0];hits+=all[b][l].hit;}
            }
        }
        if(denied){assert(same==records&&records==N*8*T);pairs<<m<<','<<same<<','<<records<<'\n';}
        double den=3*N*(T/2);
        cout<<m<<" P earlier "<<hi/den<<" P later "<<lo/den<<" accuracy "<<hits/den<<endl;
    }
    assert(s&&curve&&life&&trace&&pairs);
}

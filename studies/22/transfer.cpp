// Separate practice and demand. Output cells see no utility, grades, or role names.
#include "base.hpp"
constexpr int H=9,G=6;
const Row tasks[G]={{4,2,1},{4,1,2},{2,4,1},{2,1,4},{1,4,2},{1,2,4}};
struct Net{
    int w[H][3][16][3]={},freq[G][3]={};
    void see(int context,int button,int topic,int z,int y,int times=1){
        auto r=w[context][topic][4*z+y];
        for(int i=0;i<3;i++)r[i]+=times*(3*(i==button)-1);
    }
    void ask(int cue,int topic,int n=1){freq[cue][topic]+=n;}
    Row scores(int context,int cue)const{
        Row s{};
        for(int t=0;t<3;t++)for(auto &cell:w[context][t])
            for(int i=0;i<3;i++)s[i]+=freq[cue][t]*max(0,cell[i]);
        return s;
    }
};
struct Device{
    Row buttons,labels;
    array<int,H> weather;
    array<int,G> agenda;
    Code z[3],y[3];
    Device(RNG &g){
        buttons=perm<3>(g);labels=perm<3>(g);
        weather=perm<H>(g);agenda=perm<G>(g);
        for(int k=0;k<3;k++){z[k]=perm<4>(g);y[k]=perm<4>(g);}
    }
};
struct Result{
    int n=0,win=0,gain=0,possible=0,base=0;
    Row choices{};
    void measure(Row s,const Row &motor,Row needs,Row diff,int start){
        int high=*max_element(s.begin(),s.end());
        int mass=6/count(s.begin(),s.end(),high);
        Row truth{};for(int j=0;j<3;j++)truth[j]=needs[j]*diff[j];
        int best=*max_element(truth.begin(),truth.end());
        ++n;possible+=6*best;base+=6*start;
        for(int a=0;a<3;a++)if(s[a]==high){
            int k=motor[a];
            choices[k]+=mass;gain+=mass*truth[k];win+=mass*(truth[k]==best);
        }
    }
    void emit(ostream &o)const{
        o<<n<<','<<win<<','<<gain<<','<<possible<<','<<base;
        for(int x:choices)o<<','<<x;
        o<<'\n';
    }
};
int main(){
    ofstream stats("results/transfer.csv"),grid("results/grid.csv"),ab("results/challenges.csv"),
             rec("results/practice.csv");
    const string fields="n,optimal6,gain6,best6,base6,P6,N6,R6\n";
    stats<<"mode,id,"<<fields;grid<<"mode,demand,h,"<<fields;
    ab<<"mode,"<<fields;
    rec<<"mode,h,role,topic,z,y,n\n";
    const string names[]={"exact","size16","size64","size256","size1024"};
    const int size[]={0,16,64,256,1024};
    for(int variant=0;variant<5;variant++){
        RNG seeds=master(15+variant);
        string name=names[variant];
        int n=size[variant];
        Result g[G][H],sum;
        for(int id=0;id<N;id++){
            RNG config(seeds()),env(seeds()),queries(seeds());
            Device dev(config);Net net;
            for(int h=0;h<H;h++)for(int a=0;a<3;a++)for(int j=0;j<3;j++){
                int k=dev.buttons[a];
                int good=j==k?8:(j==0?8-h:0);
                int obs[4][4]={};
                if(!n){
                    // 128 equal-weight realizations per button and topic.
                    for(int t=0;t<4;t++)for(int f=0;f<4;f++){
                        obs[dev.z[j][t]][dev.y[j][t]]+=good;
                        obs[dev.z[j][f]][dev.y[j][t]]+=8-good;
                    }
                }else for(int r=0;r<n;r++){
                    U u=env();int truth=u&3,noise=(u>>2)&3;
                    int read=int((u>>4)&7)<good?truth:noise;
                    ++obs[dev.z[j][read]][dev.y[j][truth]];
                }
                for(int z=0;z<4;z++)for(int y=0;y<4;y++){
                    net.see(dev.weather[h],a,dev.labels[j],z,y,obs[z][y]);
                    if(id==0&&(variant==0||variant==2))rec<<name<<','<<h<<','<<k<<','<<j<<','<<z<<','<<y<<','<<obs[z][y]<<'\n';
                }
            }
            for(int t=0;t<G;t++){
                if(n)for(int r=0;r<n;r++)net.ask(dev.agenda[t],dev.labels[topic(queries,tasks[t])]);
                else for(int j=0;j<3;j++)net.ask(dev.agenda[t],dev.labels[j],tasks[t][j]);
            }
            Result life;
            for(int t=0;t<G;t++)for(int h=0;h<H;h++){
                Row v=net.scores(dev.weather[h],dev.agenda[t]);
                auto apply=[&](Result &res){res.measure(v,dev.buttons,tasks[t],{h,8,8},tasks[t][0]*(8-h));};
                apply(life);apply(sum);apply(g[t][h]);
            }
            stats<<name<<','<<id<<',';life.emit(stats);
        }
        for(int t=0;t<G;t++)for(int h=0;h<H;h++){
            grid<<name<<','<<t<<','<<h<<',';g[t][h].emit(grid);
        }
        cout<<name<<" optimal "<<sum.win/(6.*sum.n)<<" gain "<<double(sum.gain)/sum.possible<<endl;
    }
    // Complete tables for changes in a single factor at a time.
    for(string m:{"risk","safe","backup","no_archive","obsolete","restore","destroy",
                  "changed_weather","stale_weather","changed_demand","stale_demand","broken_copy"}){
        Result s;
        auto rng=master(20);
        for(int id=0;id<N;id++){
            Device d(rng);Net net;
            Row demand={4,2,1},delta={8,8,8},base={0,0,0};
            if(m=="safe"||m=="backup"||m=="changed_weather"||m=="stale_weather"){
                base[0]=8;delta[0]=0;
            }
            if(m=="no_archive"||m=="restore")demand={1,2,4};
            if(m=="no_archive")delta[2]=0;
            if(m=="obsolete")demand={0,4,3};
            if(m=="changed_demand"||m=="stale_demand")demand={1,2,4};
            if(m=="destroy"){base[0]=8;delta[0]=-8;}
            if(m=="broken_copy")delta[0]=0;
            Row forecast=m=="stale_demand"?Row{4,2,1}:demand;
            for(int j=0;j<3;j++){
                net.ask(d.agenda[0],d.labels[j],forecast[j]);
                for(int a=0;a<3;a++){
                    int r=base[j]+(d.buttons[a]==j)*delta[j];
                    if(m=="stale_weather"&&j==0)r=d.buttons[a]==0?8:0;
                    for(int t=0;t<4;t++)for(int k=0;k<4;k++){
                        net.see(d.weather[0],a,d.labels[j],d.z[j][t],d.y[j][t],r);
                        net.see(d.weather[0],a,d.labels[j],d.z[j][k],d.y[j][t],8-r);
                    }
                }
            }
            s.measure(net.scores(d.weather[0],d.agenda[0]),d.buttons,demand,delta,demand[0]*base[0]);
        }
        ab<<m<<',';s.emit(ab);
    }
    assert(ab&&rec&&stats&&grid);
}

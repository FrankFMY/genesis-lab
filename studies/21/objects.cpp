// An acquired lesson gives demonstrations. No full test object occurs in calibration.
#include "maps.hpp"
using I=long long;
constexpr int K=75;
#include "network.hpp"
using Example=array<int,6>;
int encode(Example x){
    int code=0;
    for(int k=0;k<6;k++)code+=x[k]<<(2*k);
    return code;
}
Example decode(int e){
    Example v;
    for(int k=0;k<6;k++)v[k]=(e>>(2*k))&3;
    return v;
}
struct Rule{
    int a,b;
    Relay f;
    void init(RNG &g){
        a=draw(g,6);b=(a+1+draw(g,5))%6;
        shuffle_keys(f,g);
    }
    int apply(Example v,bool interaction)const{return f[(v[a]+(interaction?v[b]:0))%4];}
};
array<int,64> examples(RNG &g,bool random){
    array<int,64> result;
    if(random){
        bool seen[4096]={};
        for(auto &x:result){
            do x=draw(g,4096);while(seen[x]);
            seen[x]=true;
        }
    }else{
        array<int,6> perm;
        shuffle_keys(perm,g);
        Relay code[6];for(auto &u:code)shuffle_keys(u,g);
        for(int i=0;i<64;i++){
            auto [x,y,z]=words(i);
            Example raw={x,y,z,(x+y)%4,(y+z)%4,(x+z)%4},v;
            for(int j=0;j<6;j++)v[j]=code[j][raw[perm[j]]];
            result[i]=encode(v);
        }
    }
    return result;
}
int main(){
    ifstream sf("seeds.txt");
    U seeds[32];for(auto &u:seeds)sf>>u;
    assert(sf);
    ofstream samples("results/objects.csv"),demo("results/examples.csv");
    samples<<"mode,id,pick,now,hit12,hit_useful12,hit_other12,n\n";
    demo<<"context,object,answer,source,request,topic,coordinate,target_code\n";
    for(string m:{"raw","random_rows","fair","flat","unwritten","interaction","remote","unseen","jitter","jitter_all",
                  "natural","natural_fair","natural_c","natural_cfair"}){
        RNG master(seeds[22]),newrules(seeds[31]);
        I total=0,all=0;
        int picked=0;
        bool jitter=m=="jitter"||m=="jitter_all",every=m=="jitter_all";
        bool nonlinear=m=="interaction";
        // Additional robustness probes after the planned series.
        bool ordinary=m.substr(0,7)=="natural",center=m=="natural_c"||m=="natural_cfair";
        for(int id=0;id<N;id++){
            RNG model(master()),training(master()),info(master()),actor(master()),test(master()),meter(master());
            RNG scale(newrules()),laws(newrules()),design(newrules()),jitter_rng(newrules());
            World w;for(auto &t:w)t.init(model);
            World alt=w;alt[2].init(model);
            int shift=1+draw(model,2);
            for(int j=0;j<D;j++)alt[2].parent[j]=w[2].parent[(j+shift)%D];
            Keys topics,motors{0,1,2};
            shuffle_keys(topics,model);
            auto &truth=(m=="remote"||m=="unseen")?alt:w;
            auto &observed=m=="remote"?alt:w;
            Network original;
            for(int t=0;t<L;t++){
                learn(original,t,observed[t],ordinary?64:0,center,false,training);
                if(every)for(int r=0;r<64;r++)if(draw(scale,2)){
                    Pattern cells={};auto x=words(r),y=observed[t].apply(x);
                    for(int j=0;j<D;j++){
                        light(cells,D*t+j,x[j],false);
                        light(cells,D*(t+1)+j,y[j],false);
                    }
                    original.expose(cells);
                }
            }
            for(int h=0;h<D;h++)for(int k=0;k<4;k++){
                Pattern cells={};cells[48+h]=1;
                int v=(jitter||m=="flat")?k:draw(info,Q);
                light(cells,9+topics[h],v,center);
                original.expose(cells,jitter?1+draw(jitter_rng,2):1);
            }
            int requests=0,now=0,score[2]={},n=0;
            for(int h=0;h<D;h++){
                Network net=original;
                int j=topics[h],correct=source(truth,j);
                auto wave=net.spread(48+h,4);
                int i=m.find("fair")!=string::npos?draw(actor,D):choose(wave,motors,"raw",actor).arm;
                requests+=i==correct;
                Rule r[D];for(auto &a:r)a.init(laws);
                Relay target;
                for(int s=0;s<4;s++){
                    Keys v={s,s,s};
                    for(auto &a:truth)v=a.apply(v);
                    target[s]=v[j];
                }
                bool used[4096]={};
                for(int x:examples(design,m=="random_rows"||ordinary)){
                    assert(!used[x]);used[x]=true;
                    auto f=decode(x);
                    int label=r[i].apply(f,nonlinear);
                    Pattern a={};
                    for(int l=0;l<6;l++)for(int u=0;u<4;u++)
                        a[51+4*l+u]=center?4*(f[l]==u)-1:(f[l]==u);
                    light(a,i,label,center);
                    if(m!="unwritten")net.expose(a,every?1+draw(scale,2):1);
                    if(id==0&&m=="raw"){
                        demo<<h<<','<<x<<','<<label<<','<<correct<<','<<i<<','<<j<<','<<r[correct].a<<',';
                        for(int v=0;v<4;v++)demo<<target[r[correct].f[v]];
                        demo<<'\n';
                    }
                }
                now+=draw(test,4)==draw(meter,4);
                // Factor the shortest walk through the only A channel seen with features.
                I pre[6][4][4]={};
                for(int a=0;a<4;a++){
                    auto propagation=net.spread(4*i+a,3);
                    for(int l=0;l<6;l++)for(int v=0;v<4;v++)for(int u=0;u<4;u++)
                        pre[l][v][u]+=net.w[51+4*l+v][4*i+a]*propagation[36+4*j+u];
                }
                if(id<2)for(int l=0;l<6;l++)for(int v=0;v<4;v++){
                    auto full=net.spread(51+4*l+v,4);
                    for(int u=0;u<4;u++)assert(full[36+4*j+u]==pre[l][v][u]);
                }
                for(int e=0;e<4096;e++)if(!used[e]){
                    ++n;
                    auto f=decode(e);
                    int answer=target[r[correct].apply(f,nonlinear)];
                    I z[4]={};
                    for(int l=0;l<6;l++)for(int v=0;v<4;v++)z[v]+=pre[l][f[l]][v];
                    I top=*max_element(z,z+4);
                    if(z[answer]==top)score[i==correct]+=12/count(z,z+4,top);
                }
            }
            assert(n==3*4032);
            samples<<m<<','<<id<<','<<requests<<','<<now<<','<<score[0]+score[1]<<','<<score[1]<<','<<score[0]<<','<<n<<'\n';
            picked+=requests;all+=n;total+=score[0]+score[1];
        }
        cout<<m<<" chosen "<<double(picked)/(N*D)<<" expected score "<<double(total)/(12*all)<<endl;
    }
    assert(samples&&demo);
}

// Passive undirected coactivation. The network receives sets of cells.
// No address paths, usefulness tags, target symbols or performance signals are used to choose.
#include "maps.hpp"
using I=long long;
constexpr int K=51;
#include "network.hpp"
struct Spec{string name;int seed=23,n=0,topics=4;bool contrast=false;};
int main(){
    ifstream sf("seeds.txt");
    U seeds[32];for(auto &u:seeds)sf>>u;
    assert(sf);
    ofstream samples("results/spread.csv"),record("results/waves.csv"),lessons("results/glimpses.csv");
    samples<<"mode,id,p,first,picks,now,later,strict\n"<<setprecision(12);
    record<<"id,cue,source,topic,h0,h1,h2,h3";
    for(int j=0;j<12;j++)record<<",a"<<j;
    record<<'\n';
    lessons<<"id,cue_topic,ab,bc,cd,other_cd\n";
    for(auto spec:initializer_list<Spec>{
        {"raw"},{"minimum"},{"proportional"},{"remote"},{"unseen"},{"flat"},{"motor"},{"no_cue"},
        {"one",24,0,1},{"three",25,0,3},{"sixteen",26,0,16},
        {"extra",27},{"extra_c",27,0,4,true},
        {"random16",28,16},{"center16",28,16,4,true},
        {"random64",29,64},{"center64",29,64,4,true},
        {"random256",30,256},{"center256",30,256,4,true},
        {"random1024",31,1024},{"center1024",31,1024,4,true}}){
        string m=spec.name;
        RNG master(seeds[spec.seed-1]);
        double expected=0;
        int actual=0,total=0;
        for(int id=0;id<N;id++){
            RNG model(master()),training(master()),info(master()),actor(master()),test(master()),meter(master());
            World w;
            for(auto &t:w)t.init(model);
            World alt=w;
            alt[2].init(model);
            int shift=1+draw(model,2);
            for(int j=0;j<D;j++)alt[2].parent[j]=w[2].parent[(j+shift)%D];
            Keys topics,motors{0,1,2};
            shuffle_keys(topics,model);
            if(m=="motor")shuffle_keys(motors,model);
            if(m=="raw"){
                lessons<<id;
                for(auto row:{topics,w[0].parent,w[1].parent,w[2].parent,alt[2].parent}){
                    lessons<<',';for(int j:row)lessons<<j;
                }
                lessons<<'\n';
            }
            auto &truth=(m=="remote"||m=="unseen")?alt:w;
            auto &observed=m=="remote"?alt:w;
            Network net;
            for(int t=0;t<L;t++)
                learn(net,t,observed[t],spec.n,spec.contrast,t==0&&(m=="extra"||m=="extra_c"),training);
            int hist[D][Q]={};
            for(int h=0;h<D;h++)for(int k=0;k<spec.topics;k++){
                Pattern cells={};cells[48+h]=1;
                int v=m=="flat"?k:draw(info,Q);
                hist[h][v]++;
                light(cells,9+topics[h],v,spec.contrast);
                net.expose(cells);
            }
            double p=0;int first=0,now=0,requests=0,later=0,strict=0;
            for(int h=0;h<D;h++){
                int j=topics[h],correct=source(truth,j);
                auto wave=net.spread(m=="no_cue"?-1:48+h,4);
                if(m=="raw"){
                    record<<id<<','<<h<<','<<correct<<','<<j;
                    for(int v:hist[h])record<<','<<v;
                    for(int v=0;v<12;v++)record<<','<<wave[v];
                    record<<'\n';
                }
                auto result=choose(wave,motors,m,actor);
                p+=result.p[correct]/D;strict+=result.p[correct]>1./3+1e-10;
                int i=result.arm;
                requests+=i==correct;if(!h)first=i==correct;
                // The new lesson value is unavailable until after the request.
                Keys v=words(draw(test,64));
                int early=draw(test,Q);
                int immediate=draw(meter,Q);
                auto forward=net.spread(4*i+v[i],3);
                int guess=best(forward.data()+36+4*j,4,meter);
                for(auto &a:truth)v=a.apply(v);
                later+=guess==v[j];now+=early==immediate;
            }
            samples<<m<<','<<id<<','<<p<<','<<first<<','<<requests<<','<<now<<','<<later<<','<<strict<<'\n';
            expected+=p;actual+=requests;total+=later;
        }
        cout<<m<<" p "<<expected/N<<" chosen "<<double(actual)/(N*D)
            <<" accuracy "<<double(total)/(N*D)<<endl;
    }
    assert(samples&&record&&lessons);
}

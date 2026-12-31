// One-step source substitutions on the retained history of each main start.
#include "selector.hpp"
struct Contrast{
    int n=0,checks=0,w=0,observed=0,policy=0,forceW=0,forceE=0;
};
int main(){
    RNG root=master(8);
    ofstream out("results/contrast_starts.csv");
    out<<"id,weak,synthetic,accept,n,checks,W,realized,chosen2,W2,E2\n";
    for(int id=0;id<N;++id){
        RNG cfg(root()),world(root()),act(root()),tie(root());
        Device dev(cfg);Readout<256> agent;Contrast count[2][2][2];
        for(int i=0;i<49152;++i){
            int ctx=i%2,weak=ctx^(id%2)^int(i/16384==1);
            U v=world();
            int b=v&1,addr=(2*ctx+b)^dev.mask;
            auto fail=[&](int pos,int length,int cut){return int((v>>pos)&((1<<length)-1))<cut;};
            int s=b^fail(1,3,1+weak),shadow=b^fail(4,3,1+weak),t=(v>>7)&1;
            int a=agent.pick(addr,act),k=dev.role[a];
            int x[]={s^fail(9,3,2-weak),b^int(!fail(15,4,11)),t^fail(23,2,1)};
            int z[]={s^fail(12,3,2-weak),b^int(!fail(19,4,11)),t^fail(25,2,1)};
            int pred[3]={},key[3]={}; // -1 denotes a fair tie
            for(int j=0;j<3;j++){
                int u=dev.button(j);
                key[j]=2*(x[j]^(dev.code[u]>>1));
                auto p=agent.cell[addr][u].c+key[j];
                pred[j]=p[0]==p[1]?-1:int(p[1]>p[0])^(dev.code[u]&1);
            }
            int factual=pred[k]<0?draw(tie,2)^(dev.code[a]&1):pred[k];
            if(i%16384>=8192)for(int fake:{0,1})for(int accept:{0,1}){
                int truth=fake?shadow:s;
                auto twice=[&](int j){
                    if(k==2)return 2*(b==truth);
                    int guess=accept?x[j]:pred[j];
                    return guess<0?1:2*(guess==truth);
                };
                auto &q=count[weak][fake][accept];
                ++q.n;q.checks+=k!=2;q.w+=k==0;
                q.observed+=truth==(k==2?b:accept?x[k]:factual);
                q.policy+=twice(k);q.forceW+=twice(0);q.forceE+=twice(1);
            }
            agent.cell[addr][a].put(key[k]+(z[k]^(dev.code[a]&1)));
        }
        for(int weak:{0,1})for(int fake:{0,1})for(int accept:{0,1}){
            auto &q=count[weak][fake][accept];
            out<<id<<','<<weak<<','<<fake<<','<<accept<<','<<q.n<<','<<q.checks<<','<<q.w<<','
               <<q.observed<<','<<q.policy<<','<<q.forceW<<','<<q.forceE<<'\n';
        }
    }
    assert(out);
}

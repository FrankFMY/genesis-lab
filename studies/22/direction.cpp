#include "response.hpp"
enum Kind{intact,blank,jam,twist};
int main(){
    ofstream data("results/direction.csv"),sample("results/directional_examples.csv");
    data<<"depth,world,readout,n,P6,N6,R6,opt6,success168,oracle28\n";
    sample<<"world,motor,role,topic,z,y,count,link\n";
    for(int depth:{0,64,256}){
        int n=depth?depth:16;
        for(string name:{"risk","safe","backup","obsolete","restore","no_archive","destroy","jam","twist","false_ref","all_lost"}){
            auto roots=master(depth==0?21:depth==64?22:23);
            int hits[4]={},correct[4]={},tot[4][3]={},oracle=0;
            for(int id=0;id<N;id++){
                RNG config(roots()),training(roots()),schedule(roots());
                Row buttons=perm<3>(config),topics=perm<3>(config);
                Code z[3],y[3],ref[3];
                for(int j=0;j<3;j++){
                    z[j]=perm<4>(config);y[j]=perm<4>(config);
                    for(int t=0;t<4;t++)ref[topics[j]][z[j][t]]=y[j][(t+(j==0&&name=="false_ref"))%4];
                }
                Row p={4,2,1},freq{};
                if(name=="restore"||name=="no_archive")p={1,2,4};
                if(name=="obsolete")p={0,4,3};
                if(!depth)for(int j=0;j<3;j++)freq[topics[j]]=p[j];
                else for(int i=0;i<n;i++)++freq[topics[topic(schedule,p)]];
                Evidence e;Row value{};
                for(int a=0;a<3;a++)for(int j=0;j<3;j++){
                    int k=buttons[a];
                    Kind f=k==j?intact:blank;
                    if(j==0){
                        if(name=="safe"||name=="backup")f=intact;
                        if(name=="destroy")f=k==0?blank:intact;
                        if(k==0&&name=="jam")f=jam;
                        if(k==0&&name=="twist")f=twist;
                    }
                    if((j==2&&name=="no_archive")||name=="all_lost")f=blank;
                    value[a]+=p[j]*(f==intact?4:f==twist?0:1);
                    for(int i=0;i<n;i++){
                        U u=training();
                        int v=depth?int(u&3):i/4,r=depth?int((u>>2)&3):i%4;
                        int read=f==intact?v:f==blank?r:f==jam?0:(v+1)%4;
                        e.see(a,topics[j],z[j][read],y[j][v]);
                    }
                    if(id==0&&!depth)for(int r=0;r<4;r++)for(int v=0;v<4;v++)
                        sample<<name<<','<<a<<','<<k<<','<<topics[j]<<','<<r<<','<<v<<','
                            <<e.c[a][topics[j]][r][v]<<','<<ref[topics[j]][r]<<'\n';
                }
                int best=*max_element(value.begin(),value.end());oracle+=best;
                for(int k=0;k<4;k++){
                    char mode="DIAF"[k];
                    auto weight=shares(e.respond(freq,mode,mode=='A'?ref:nullptr));
                    for(int a=0;a<3;a++){
                        tot[k][buttons[a]]+=weight[a];
                        hits[k]+=weight[a]*(value[a]==best);
                        correct[k]+=weight[a]*value[a];
                    }
                }
            }
            for(int k=0;k<4;k++){
                data<<depth<<','<<name<<','<<"DIAF"[k]<<','<<N;
                for(int v:tot[k])data<<','<<v;
                data<<','<<hits[k]<<','<<correct[k]<<','<<oracle<<'\n';
            }
        }
    }
    assert(data&&sample);
}

#pragma once
using Pattern=array<I,K>;
struct Network{
    I w[K][K]={};
    void expose(const Pattern &v,int amount=1){
        int ids[K],n=0;
        for(int i=0;i<K;i++)if(v[i])ids[n++]=i;
        for(int a=0;a<n;a++)for(int b=0;b<a;b++){
            int i=ids[a],j=ids[b];
            I u=amount*v[i]*v[j];
            w[i][j]+=u;w[j][i]+=u;
        }
    }
    Pattern spread(int cell,int steps)const{
        Pattern x={};
        if(cell>=0)x[cell]=1;
        for(int t=0;t<steps;t++){
            Pattern y={};
            for(int i=0;i<K;i++)if(x[i])
                for(int j=0;j<K;j++)y[j]+=w[i][j]*x[i];
            x=y;
        }
        return x;
    }
};
void light(Pattern &x,int group,int value,bool contrast){
    for(int k=0;k<4;k++)x[4*group+k]=contrast?4*(value==k)-1:(value==k);
}
void learn(Network &net,int t,const Map &a,int n,bool contrast,bool extra,RNG &rng){
    int counts[64]={};
    for(int r=0;r<(n?n:64);r++)++counts[n?draw(rng,64):r];
    if(extra)++counts[draw(rng,64)];
    for(int r=0;r<64;r++)if(counts[r]){
        Pattern cells={};
        auto x=words(r),y=a.apply(x);
        for(int j=0;j<D;j++){
            light(cells,D*t+j,x[j],contrast);
            light(cells,D*(t+1)+j,y[j],contrast);
        }
        net.expose(cells,counts[r]);
    }
}
int best(const I *x,int n,RNG &g){
    I a=*max_element(x,x+n);
    int which[12],k=0;
    for(int i=0;i<n;i++)if(x[i]==a)which[k++]=i;
    return which[draw(g,k)];
}
struct Outcome{array<double,3> p;int arm;};
Outcome choose(Pattern wave,const Keys &motors,string rule,RNG &rng){
    if(rule=="minimum")for(int i=0;i<12;i++)wave[i]*=-1;
    I peak=*max_element(wave.begin(),wave.begin()+12);
    I weight[12],sum=0;
    array<double,3> prob{};
    for(int i=0;i<12;i++){
        weight[i]=(rule=="proportional"?wave[i]:I(wave[i]==peak));
        assert(weight[i]>=0);
        sum+=weight[i];
        prob[motors[i/4]]+=weight[i];
    }
    assert(sum>0&&sum<2000000000);
    for(auto &x:prob)x/=sum;
    int v=draw(rng,int(sum));
    for(int i=0;i<12;i++)if((v-=int(weight[i]))<0)return {prob,motors[i/4]};
    assert(false);return {};
}

// Separate adjacent observations. No end-to-end tuple is ever used to train.
#include "maps.hpp"
struct Matrix{
    double a[Q][Q]={};
    Matrix operator*(const Matrix &b)const{
        Matrix m;
        for(int i=0;i<Q;i++)for(int k=0;k<Q;k++)for(int j=0;j<Q;j++)
            m.a[i][j]+=a[i][k]*b.a[k][j];
        return m;
    }
};
struct Edge{
    int freq[Q][Q]={},n[Q]={};
    void add(int u,int v){freq[u][v]++;n[u]++;}
    int sample(int u,RNG &g)const{
        if(!n[u])return draw(g,Q);
        int k=draw(g,n[u]);
        for(int v=0;v<Q;v++)if((k-=freq[u][v])<0)return v;
        assert(false);return -1;
    }
    Matrix law()const{
        Matrix m;
        for(int i=0;i<Q;i++)for(int j=0;j<Q;j++)
            m.a[i][j]=n[i]?double(freq[i][j])/n[i]:1./Q;
        return m;
    }
};
struct Link{
    Edge f[D][D],b[D][D];
    void remember(Keys x,Keys y){
        for(int i=0;i<D;i++)for(int j=0;j<D;j++){
            f[i][j].add(x[i],y[j]);b[j][i].add(y[j],x[i]);
        }
    }
};
using Memory=array<Link,L>;
Link observe(const Map &m,int size,bool noisy,RNG &env){
    Link l;
    if(size<0){
        for(int x=0;x<64;x++)for(int y=0;y<64;y++)l.remember(words(x),words(y));
        return l;
    }
    for(int i=0;i<(size?size:64);i++){
        auto x=words(size?draw(env,64):i),y=m.apply(x);
        if(noisy)for(int &v:y)if(!draw(env,4))v=draw(env,Q);
        l.remember(x,y);
    }
    return l;
}
int request(const Memory &m,int j,int gate,RNG &g){
    if(!gate)return draw(g,D);
    for(;;){
        int path[4]={draw(g,D),draw(g,D),draw(g,D),j};
        int s=draw(g,Q),v=s;
        for(int t=2;t>=0;t--)v=m[t].b[path[t+1]][path[t]].sample(v,g);
        for(int t=0;t<3;t++)v=m[t].f[path[t]][path[t+1]].sample(v,g);
        if((v==s)==(gate>0))return path[0];
    }
}
struct Meter{
    double chance[D][D]={};
    int winners[D][D][Q][Q]={},length[D][D][Q]={};
    Meter(const Memory &m,int gate){
        for(int j=0;j<D;j++){
            double mass=0;
            for(int i=0;i<D;i++){
                double scores[Q][Q]={};
                for(int b=0;b<D;b++)for(int c=0;c<D;c++){
                    Matrix f=m[0].f[i][b].law()*m[1].f[b][c].law()*m[2].f[c][j].law();
                    Matrix r=m[2].b[j][c].law()*m[1].b[c][b].law()*m[0].b[b][i].law();
                    Matrix cycle=r*f;
                    double ret=0;
                    for(int x=0;x<Q;x++){
                        ret+=cycle.a[x][x]/Q;
                        for(int y=0;y<Q;y++)scores[x][y]+=f.a[x][y];
                    }
                    chance[j][i]+=gate==0?1:gate>0?ret:1-ret;
                }
                mass+=chance[j][i];
                for(int x=0;x<Q;x++){
                    auto a=scores[x];
                    double top=*max_element(a,a+Q);
                    for(int y=0;y<Q;y++)if(top-a[y]<1e-12)
                        winners[j][i][x][length[j][i][x]++]=y;
                }
            }
            assert(mass>0);
            for(double &v:chance[j])v/=mass;
        }
    }
    int forecast(int j,int i,int x,RNG &g)const{
        return winners[j][i][x][draw(g,length[j][i][x])];
    }
};
int main(){
    ifstream sf("seeds.txt");
    U seeds[32];for(auto &u:seeds)sf>>u;
    assert(sf);
    ofstream stats("results/transfer.csv"),examples("results/maps.csv"),freq("results/edges.csv");
    stats<<"mode,id,p_reference,first,hits,present,future,actual_if_chosen,all_shifted\n"<<setprecision(12);
    examples<<"id,stage,output,input,permutation\n";
    freq<<"mode,stage,input,output,x,n0,n1,n2,n3\n";
    for(auto mode:{"balanced","changed","stale","broken","closed","reverse","uniform","iid16","iid64","iid256","corrupt"}){
        string m=mode;
        int idx=m=="iid16"?19:m=="iid64"?20:m=="iid256"?21:m=="corrupt"?22:18;
        int size=idx==18?0:idx==19?16:idx==20?64:256;
        int gate=m=="uniform"?0:m=="reverse"?-1:1;
        RNG master(seeds[idx-1]);
        double expected=0;
        int real=0,accuracy=0;
        for(int id=0;id<N;id++){
            RNG model(master()),training(master()),testing(master()),actor(master()),coin(master());
            World w;
            for(auto &a:w)a.init(model);
            World alt=w;
            alt[2].init(model);
            int shift=1+draw(model,2);
            for(int j=0;j<D;j++)alt[2].parent[j]=w[2].parent[(j+shift)%D];
            bool change=m=="changed"||m=="stale";
            World truth=change?alt:w;
            Memory mem;
            for(int t=0;t<L;t++)mem[t]=observe(w[t],size,m=="corrupt",training);
            if(m=="changed"||m=="broken")mem[2]=observe(alt[2],0,false,training);
            if(m=="closed")mem[2]=observe(w[2],-1,false,training);
            if(m=="balanced")for(int t=0;t<=L;t++)for(int j=0;j<D;j++){
                auto &a=t==L?alt[2]:w[t];
                examples<<id<<','<<t<<','<<j<<','<<a.parent[j]<<',';
                for(int v:a.code[j])examples<<v;
                examples<<'\n';
            }
            if(!id&&(m=="balanced"||m=="changed"||m=="iid16"||m=="corrupt"))
                for(int t=0;t<L;t++)for(int i=0;i<D;i++)for(int j=0;j<D;j++)for(int x=0;x<Q;x++){
                    freq<<m<<','<<t<<','<<i<<','<<j<<','<<x;
                    for(int v:mem[t].f[i][j].freq[x])freq<<','<<v;
                    freq<<'\n';
                }
            Meter meter(mem,gate);
            double p=0;bool shifted=true;
            for(int j=0;j<D;j++){
                int right=source(truth,j);
                p+=meter.chance[j][right]/D;
                int alternate=source(change?w:alt,j);
                assert(right!=alternate);
                shifted&=meter.chance[j][right]>meter.chance[j][alternate]+1e-12;
            }
            int hits=0,first=0,present=0,future=0,good=0;
            for(int t=0;t<R;t++){
                int j=draw(testing,D);
                int i=request(mem,j,gate,actor);
                Keys x=words(draw(testing,64));
                int now=draw(testing,Q),random=draw(testing,Q);
                int guess=meter.forecast(j,i,x[i],coin);
                int instant=draw(coin,Q);
                int y=random;
                if(m!="closed"){
                    auto v=x;
                    for(auto &link:truth)v=link.apply(v);
                    y=v[j];
                }
                bool hit=i==source(truth,j);
                if(!t)first=hit;
                hits+=hit;present+=instant==now;future+=guess==y;good+=hit&&guess==y;
            }
            stats<<m<<','<<id<<','<<p<<','<<first<<','<<hits<<','<<present<<','<<future<<','<<good<<','<<shifted<<'\n';
            expected+=p;real+=hits;accuracy+=future;
        }
        cout<<m<<" expected "<<expected/N<<" chosen "<<double(real)/(R*N)
            <<" accuracy "<<double(accuracy)/(R*N)<<endl;
    }
    assert(stats&&examples&&freq);
}

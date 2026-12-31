#include <bits/stdc++.h>
using namespace std;
using U=uint32_t;
using Law=array<uint8_t,16>;
using Options=array<U,16>;
U allowed[16][16];
Law row{};
vector<Law> laws;
int N,M;
void build(int i,Options domain) {
    if(i==M){laws.push_back(row);return;}
    for(U values=domain[i];values;values&=values-1) {
        int v=__builtin_ctz(values);
        row[i]=v;
        auto next=domain;
        bool ok=true;
        for(int j=i+1;j<M;j++)if(!(next[j]&=allowed[i^j][v])){ok=false;break;}
        if(ok)build(i+1,next);
    }
}
U bit(int x,int i){
    int u=(x&((1<<i)-1))|((x>>(i+1))<<i);
    return 1u<<(i*(M/2)+u);
}
struct Item{uint64_t sig;U law;int source;bool hasfirst;};
Item analyze(const Law&g){
    U known=0,all=0,test=0;
    int source=-1,ind[16]={};
    for(int x=0;x<M;x++){
        int in=(M-1)^(x^g[x]);
        ind[x]=__builtin_popcount(in);
        if(!ind[x]){assert(source<0);source=x;}
        for(int i=0;i<N;i++)if(in>>i&1){
            if(ind[x]>=2)known|=bit(x,i);
            if(x>>i&1)all|=bit(x,i);
        }
    }
    assert(source>=0);
    // Independently simulate every one-hidden-port query.
    for(int j=0;j<N;j++)for(int x=0;x<M;x++)if(!(x>>j&1)){
        int y=x|(g[x]&(1<<j));
        assert(!((y^g[y])&(1<<j)));
        for(int i=0;i<N;i++)if(i!=j){
            int z=x&~(1<<i);
            int t=z|(g[z]&(1<<j));
            assert(!((g[t]^g[y])&(1<<i)));
            int sink=(x&~(1<<i))|(g[y]&(1<<i));
            sink|=g[sink]&(1<<j);
            assert(!((sink^g[sink])&((1<<i)|(1<<j))));
            test|=bit(sink,i)|bit(sink,j);
        }
    }
    assert(known==test);
    bool first=false;
    for(int i=0;i<N;i++){
        U mask=((1u<<(M/2))-1)<<(i*(M/2));
        if((all&mask)==mask||!(all&mask))first=true;
        assert(__builtin_popcount(known&mask)==M/2-1);
    }
    return {uint64_t(known)<<32|(all&known),all,source,first};
}
int height(const vector<Item>&v,int begin,int m){
    if(!(m&(m-1)))return 0;
    int best=99;
    for(int i=0;i<N;i++){
        int left=0;
        for(int k=0;k<=N;k++)if((m>>k&1)&&(v[begin+k].source>>i&1))left|=1<<k;
        if(!left||left==m)continue;
        best=min(best,1+max(height(v,begin,left),height(v,begin,m^left)));
    }
    return best;
}
int main(){
 ofstream out("forest.csv");out<<"n,variants,without_first,depth_single_edge,classes,laws\n";
 for(N=2;N<=4;N++){
    M=1<<N;laws.clear();memset(allowed,0,sizeof(allowed));
    for(int d=1;d<M;d++)for(int a=0;a<M;a++)for(int b=0;b<M;b++)
       if(d&~(a^b))allowed[d][a]|=1u<<b;
    Options domain;domain.fill((1u<<M)-1);domain[0]=1;
    build(0,domain);
    vector<Item> v;v.reserve(laws.size());
    for(const auto&g:laws)v.push_back(analyze(g));
    sort(v.begin(),v.end(),[](auto&a,auto&b){return a.sig<b.sig;});
    map<array<int,3>,long long> dist;int ambiguous=0,mix=0,no=0,positive=0,maxd=0;
    for(int start=0,stop;start<int(v.size());start=stop){
        for(stop=start+1;stop<int(v.size())&&v[stop].sig==v[start].sig;stop++){}
        int k=stop-start;assert(k<=N+1);
        int nofirst=0;set<int> roots;U known=v[start].sig>>32;
        // The entire connected component of the unknown edges containing the source.
        set<int> comp{v[start].source};
        for(int it=0;it<N;it++)for(int x:comp)for(int i=0;i<N;i++)
            if(!(known&bit(x,i)))comp.insert(x^(1<<i));
        for(int j=start;j<stop;j++){
            nofirst+=!v[j].hasfirst;roots.insert(v[j].source);
            for(int t=start;t<stop;t++)
                assert(__builtin_popcount(v[j].law^v[t].law)==__builtin_popcount(v[j].source^v[t].source));
        }
        assert(comp==roots&&int(roots.size())==k);
        no+=nofirst;
        if(nofirst&&nofirst!=k){
            assert(nofirst==1);ambiguous+=k;mix++;
            bool dis=false;
            for(int i=0;i<N;i++){
                U mask=((1u<<(M/2))-1)<<(i*(M/2))&~known;
                int a=0,b=0;
                for(int j=start;j<stop;j++){
                  int answer=(v[j].law&mask)!=0;
                  if(v[j].hasfirst)a|=1<<answer;else b|=1<<answer;
                }
                if(!(a&b))dis=true;
            }
            assert(dis);
        }
        if(nofirst==k)positive+=k;
        int d=height(v,start,(1<<k)-1);
        assert(d<=k-1);
        maxd=max(maxd,d);
        dist[{k,nofirst,d}]+=M;
    }
    long long total=0;
    for(auto &a:dist){auto [k,h,d]=a.first;total+=a.second;out<<N<<","<<k<<","<<h<<","<<d<<","<<a.second<<","<<a.second*k<<"\n";}
    cout<<"n "<<N<<" tables "<<laws.size()*M<<" classes "<<total<<" N "<<no*M<<" onlyN "<<positive*M<<" mixed_classes "<<mix*M<<" mixed_laws "<<ambiguous*M<<" max_bits "<<maxd<<endl;
 }
}

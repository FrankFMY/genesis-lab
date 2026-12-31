// Second implementation. Build with GCC or Clang on a little-endian host.
#include <iostream>
#include <fstream>
#include <cassert>
#include <algorithm>
#include <cstdint>
#include <array>
#include <vector>
#include <set>
#include <string>
#include <sstream>
#include <numeric>
using namespace std;
using u=uint64_t;
using wide=__uint128_t;
constexpr int L=48, N=65536;
constexpr u S=10000000000ULL;
using Adj=array<int,L>;
using Big=array<uint32_t,9>;
Big powerProduct(u a,u x,int k){
    Big b{};b[8]=a;b[7]=a>>32;
    while(k--){
        wide carry=0;
        for(int i=8;i>=0;--i){wide p=wide(b[i])*x+carry;b[i]=p;carry=p>>32;}
        assert(!carry);
    }
    return b;
}
vector<vector<string>> readrows(const string& name){
    ifstream f("results/"+name+".csv");assert(f);
    string row;getline(f,row);vector<vector<string>> r;
    while(getline(f,row)){
        stringstream ss(row);string x;r.emplace_back();
        while(getline(ss,x,','))r.back().push_back(x);
    }
    return r;
}
void audit_orientation(int n){
    int bound=1<<n;
    for(const auto& row:readrows(string("orientation")+to_string(n))){
        int rule=stoi(row[1]),r=stoi(row[2]),certain=0,full=0,both=0;
        vector<int> assigned(1<<(2*r+1),-1);
        for(int word=0;word<bound;word++){
            int y=0,mask=0;
            auto cell=[&](int i){return (word>>((i+n)%n))&1;};
            for(int i=0;i<n;++i){
                int code=4*cell(i-1)+2*cell(i)+cell(i+1);
                mask|=1<<code;
                y|=((rule>>code)&1)<<i;
            }
            bool bad=false;
            for(int i=0;i<n;i++){
                int code=0;
                for(int d=-r;d<=r;d++)code=code*2+((y>>((i+n+d)%n))&1);
                if(assigned[code]>=2*word && (assigned[code]&1)!=cell(i)){bad=true;break;}
                assigned[code]=2*word+cell(i);
            }
            certain+=bad;full+=mask==255;both+=(mask==255)&&bad;
        }
        assert(bound==stoi(row[3])&&certain==stoi(row[4])&&full==stoi(row[5])&&both==stoi(row[6]));
    }
    cout<<"Orientation by reverse lookup, size "<<n<<" OK"<<endl;
}
int main(){
    audit_orientation(8); audit_orientation(12);
    vector<Adj> h(N),seen(N);
    vector<int> minrot(N);
    for(int p=0;p<N;p++){
        int x=p;minrot[p]=p;
        for(int t=0;t<16;t++){
            x=(x>>1)+32768*(x%2);
            minrot[p]=min(minrot[p],x);
        }
        array<int,L> grid{},next{};
        for(int j=16;j<L;j++)grid[j]=(p>>(j%16))&1;
        auto initial=grid;
        for(int t=0;t<16;t++){
            for(int j=0;j<L;j++){
                int a=grid[(j+47)%L],b=grid[j],c=grid[(j+1)%L];
                next[j]=int(a!=c);
                seen[p][j]|=1<<(4*a+2*b+c);
                h[p][j]+=b<<t;
            }
            grid=next;
        }
        assert(grid==initial);
    }
    auto maps=readrows("maps");assert(maps.size()==96);
    for(auto line:maps){
        int j=stoi(line[1]);bool canon=line[0]=="canonical";
        vector<int> f(N,-1),deg(N);int first=0,second=0,self=0;
        for(int i=0;i<N;i++)if(seen[i][j]==255){
            f[i]=canon?minrot[h[i][j]]:h[i][j];deg[f[i]]++;
            first++;self+=f[i]==i;second+=seen[f[i]][j]==255;
        }
        // Remove all nodes of in-degree zero. The residue is a disjoint union of cycles.
        vector<int> q;
        for(int i=0;i<N;i++)if(!deg[i])q.push_back(i);
        for(size_t i=0;i<q.size();i++){
            int y=f[q[i]];if(y>=0&&!--deg[y])q.push_back(y);
        }
        int cyclic=N-q.size(),inf=cyclic,loops=0,largest=0;
        vector<bool> live(N),visited(N);
        for(int i=0;i<N;i++)if(deg[i]&&!visited[i]){
            int k=i,l=0;loops++;
            do{assert(deg[k]==1);visited[k]=true;live[k]=true;l++;k=f[k];}while(k!=i);
            largest=max(largest,l);
        }
        for(auto it=q.rbegin();it!=q.rend();it++)if(f[*it]>=0&&live[f[*it]]){live[*it]=true;inf++;}
        assert(first==stoi(line[2])&&second==stoi(line[3]));
        assert(inf==stoi(line[19])&&cyclic==stoi(line[20])&&loops==stoi(line[21]));
        assert(largest==stoi(line[22])&&self==stoi(line[23]));
    }
    cout<<"Direct cells + graph peeling: 96 maps OK"<<endl;
    auto bounds=readrows("bounds_probability");assert(bounds.size()==6);
    for(auto line:bounds){
        string mode=line[0];
        int r=stoi(line[1]),K=stoi(line[2]),d=stoi(line[3]),n=stoi(line[5]);
        u target=stoull(line[4]),lo=stoull(line[6]),hi=stoull(line[7]);
        vector<Adj> f(N);
        for(int i=0;i<N;i++){
            int all=0;for(int a:seen[i])all|=a;
            for(int j=0;j<L;j++){
                int m=r==48?all:r==1?seen[i][j]:seen[i][j]|seen[i][(j+1)%L];
                int x=h[i][j];
                f[i][j]=m==255?(mode=="fixed"?x:minrot[x]):N;
            }
        }
        vector<u> a(N+1),b(N+1);
        auto sum=[&](int i){u v=0;for(int z:f[i])v+=a[z];return v;};
        constexpr u e=1000000000000000ULL;
        fill(a.begin(),a.begin()+N,e);
        for(int t=0;t<d;t++){
            for(int i=0;i<N;i++)b[i]=(sum(i)+47)/48;
            a.swap(b);
        }
        u mx=*max_element(a.begin(),a.end());assert(mx==target);
        wide test=mx;for(int k=0;k<d;k++)test*=K-1;assert(test<e);
        ifstream file("results/lower_"+mode+"_"+to_string(r)+".i64",ios::binary);
        file.read(reinterpret_cast<char*>(a.data()),8*N);assert(file&&file.peek()==EOF);
        for(int i=0;i<N;i++)assert(a[i]<=S);
        assert(accumulate(a.begin(),a.end(),u(0))==lo&&lo>0);
        const u D=48*S;
        for(int i=0;i<N;i++)assert(powerProduct(S-a[i],D,K)>=powerProduct(S,D-sum(i),K));
        fill(a.begin(),a.begin()+N,S);
        for(int t=0;t<n;t++){
            for(int i=0;i<N;i++){
                u x=S-(sum(i)+47)/48;u z=x;
                for(int k=1;k<K;k++)z=wide(z)*x/S;
                b[i]=S-z;
            }a.swap(b);
        }
        assert(lo<=hi&&accumulate(a.begin(),a.end(),u(0))==hi&&stoull(line[8])==S*N);
        cout<<mode<<", observers "<<r<<", threshold "<<K<<": exact vectors and bounds OK"<<endl;
    }
}

#include <array>
#include <vector>
#include <cassert>
#include <iostream>
#include <fstream>
#include <algorithm>
#include <cstdint>
using namespace std;
// Exact reflection quotient for one pulse at the origin of a cycle.
struct Ring {
    int b,n,h,N;
    vector<array<unsigned char,11>> ix;
    vector<int> seen, step, output;
    Ring(int base,int size):b(base),n(size),h(n/2+1),N(1){
        for(int i=0;i<h;i++)N*=b;
        ix.resize(N); seen.assign(N,-1);step.resize(N);output.resize(N);
        for(int i=0;i<N;i++){
            int u=i,x[11];
            for(int j=0;j<h;j++){x[j]=u%b;u/=b;}
            output[i]=(x[0]==b-1);
            for(int j=0;j<h;j++){
                int l=j?j-1:1, r=j+1<h?j+1:n%2?j:j-1;
                ix[i][j]=(2*b-1)*x[j]+x[l]+x[r];
            }
        }
    }
    int assess(int code, const int *f){
        int x=1,t=0,last[2]={-1,-1};
        while(seen[x]!=code){
            seen[x]=code;step[x]=t;last[output[x]]=t++;
            int y=0;
            for(int j=h-1;j>=0;j--)y=b*y+f[ix[x][j]];
            x=y;
        }
        int v=output[x];
        return last[1-v]<min(4*n,step[x]) ? v:-1;
    }
};
int main(){
    ofstream out("results/screen.csv");
    out<<"base,stage,n,initial,considered,evenSignal,oddSignal,failedHere\n";
    for(int b:{2,3}){
        int N=1;
        for(int i=1;i<b*(2*b-1);i++)N*=b;
        vector<int> pool;pool.reserve(N);
        for(int i=0;i<N;i++)pool.push_back(i);
        vector<int> order{3,6,4,5,7,8,9,10,11,12,13,14,15,16,17,18,19,20};
        vector<signed char> tag(N,0);
        int level=0;
        for(int n:order){
            Ring r(b,n);int prev=pool.size(),ev=0,od=0,m=0;
            for(int id:pool){
                int f[15]={0},x=id;
                for(int j=1;j<b*(2*b-1);j++) {f[j]=x%b;x/=b;}
                int sign=r.assess(id,f);
                if(sign<0)continue;
                int orient=sign^(n%2); // 1 means signal on even components
                if(level>0&&orient!=tag[id])continue;
                tag[id]=orient;
                pool[m++]=id;
                if(orient)ev++;else od++;
            }
            pool.resize(m);level++;
            out<<b<<','<<level<<','<<n<<','<<N<<','<<prev<<','<<ev<<','<<od<<','<<prev-m<<'\n';out.flush();
            cerr<<b<<" on "<<n<<" even "<<ev<<" odd "<<od<<"\n";
            if(n==6||n==12||n==20){
                ofstream z("results/b"+to_string(b)+"_n"+to_string(n)+".csv");z<<"id,evenSignal\n";
                for(int j:pool)z<<j<<','<<int(tag[j])<<'\n';
            }
        }
    }
}

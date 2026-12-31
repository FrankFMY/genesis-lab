#include <iostream>
#include <array>
#include <vector>
#include <string>
#include <fstream>
#include <algorithm>
using namespace std;
using Table=array<unsigned char,16>;
using Options=array<unsigned,16>;
unsigned allowed[16][16];
Table row{};
vector<Table> laws;
void build(int i,Options domain) {
    if(i==16){laws.push_back(row);return;}
    for(unsigned values=domain[i];values;values&=values-1) {
        int v=__builtin_ctz(values);
        row[i]=v;
        auto next=domain;
        bool ok=true;
        for(int j=i+1;j<16;j++)if(!(next[j]&=allowed[i^j][v])){ok=false;break;}
        if(ok)build(i+1,next);
    }
}
int failure(const Table& w,const string& path) {
    for(int s=15;s>0;s--){
        int x=s;
        for(auto c:path)x^=(x^w[x])&(1<<(c-'A'));
        if(x)return s;
    }
    return 0;
}
vector<int> hard;
int rejected=0,tested=0;
#ifndef ONLY_COUNT
ofstream failures("excluded4.csv");
#else
ofstream failures;
#endif
bool check(const string& path) {
    tested++;
    int id=-1,s=0;
    for(int j:hard){s=failure(laws[j],path);if(s){id=j;break;}}
    if(!s){
        for(int j=0;j<(int)laws.size();j++)if((s=failure(laws[j],path))){
            id=j;hard.push_back(j);break;
        }
    }
    if(!s)return true;
    rejected++;
    failures<<path<<","<<s<<",";
    for(auto v:laws[id])failures<<"0123456789abcdef"[v];
    failures<<"\n";
    return false;
}
bool visit(string p,int len,int n) {
    if((int)p.size()==len) {
        if(check(p)){cout<<"PASS "<<p<<"\n";return true;}
        return false;
    }
    for(int i=0;i<min(4,n+1);i++){
        if(!p.empty()&&p.back()=='A'+i)continue;
        if(visit(p+char('A'+i),len,max(n,i+1)))return true;
    }
    return false;
}
int main(){
    failures<<"word,start,law\n";
    for(int diff=1;diff<16;diff++)
        for(int a=0;a<16;a++)for(int b=0;b<16;b++)
            if((diff&~(a^b))!=0)allowed[diff][a]|=1u<<b;
    Options d; d.fill(65535); d[0]=1;
    build(0,d);cout<<"root zero "<<laws.size()<<" all "<<laws.size()*16<<endl;
    // Search lengths 12..15. Lengths below the first failed level are ruled out by padding.
    for(int h=12;h<=15;h++){
        rejected=tested=0;bool ok=visit("",h,0);
        cout<<h<<" tested "<<tested<<" rejected "<<rejected<<" witnesses "<<hard.size()<<endl;
        if(ok)break;
    
    }
    return 0;
}

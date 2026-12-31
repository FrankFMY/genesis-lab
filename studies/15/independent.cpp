#include <cassert>
#include <array>
#include <cstdint>
#include <iostream>
#include <fstream>
#include <vector>
#include <string>
using namespace std;
// Full labelled ring, no reflection quotient. Test the eventual signal
// by doubly advancing a trajectory until it meets the slow copy.
struct World{
    using Row=array<unsigned char,20>;
    int n,b;
    Row next(const Row &p,const unsigned char *f)const{
        Row out={};
        for(int j=0;j<n;j++)
            out[j]=f[p[j]*(2*b-1)+p[j?j-1:n-1]+p[j+1==n?0:j+1]];
        return out;
    }
    int check(const unsigned char *f)const{
        Row a={1},d=a;
        int time=0,last[]={-1,-1};
        do {
            last[(a[0]==b-1)]=time++;
            a=next(a,f); d=next(next(d,f),f);
        }while(a!=d);
        int target=(a[0]==b-1);
        if(last[1-target]>=4*n)return -1;
        do{
            if((d[0]==b-1)!=target)return -1;
            d=next(d,f);
        }while(a!=d);
        return target;
    }
};
int main(){
    ofstream out("results/independent.csv");out<<"base,n,evenSignal,oddSignal\n";
    for(int b:{2,3}){
        vector<int> v{3,6,4,5,7,8,9,10,11,12,13,14,15,16,17,18,19,20};
        int count[21][2]={};
        ofstream ids("independent_temp_"+to_string(b)+".csv");ids<<"id,evenSignal\n";
        int id=0;unsigned char z[16]={};
        while(!z[b*(2*b-1)]){
            int mode=-1;
            for(int n:v){
                int y=World{n,b}.check(z);
                if(y<0)break;
                int typ=(y==(n%2))?0:1;
                if(mode<0)mode=typ;
                if(typ!=mode)break;
                count[n][mode]++;
                if(n==20)ids<<id<<','<<mode<<'\n';
            }
            int j=1;while(++z[j]==b){z[j]=0;++j;}
            id++;
        }
        for(int n:v)out<<b<<','<<n<<','<<count[n][1]<<','<<count[n][0]<<'\n';
        ids.close();cout<<b<<" independently screened "<<id<<" tables\n";
    }
}

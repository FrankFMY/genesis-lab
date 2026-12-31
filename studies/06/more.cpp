#define ONLY_COUNT
#define main census4_main
#include "four.cpp"
#undef main
int main(){
    for(int diff=1;diff<16;diff++)
        for(int a=0;a<16;a++)for(int b=0;b<16;b++)
            if((diff&~(a^b))!=0)allowed[diff][a]|=1u<<b;
    Options d; d.fill(65535); d[0]=1;build(0,d);
    long long cycles[17]={},affected=0,all[17]={};
    for(auto &g:laws){
        bool bad=false;int maxp=1;
        for(int x=0;x<16;x++){
            int t=0,y=x;
            int visited[16]={};
            while(!visited[y]){visited[y]=++t;y=g[y];}
            int p=t+1-visited[y];
            cycles[p]+=16;
            if(p>1)bad=true;
            maxp=max(p,maxp);
        }
        all[maxp]+=16;
        if(bad)affected+=16;
    }
    cout<<"period,starts,laws_max_period\n";
    for(int i=1;i<17;i++)cout<<i<<","<<cycles[i]<<","<<all[i]<<"\n";
    cerr<<"laws with cycles "<<affected<<endl;
}

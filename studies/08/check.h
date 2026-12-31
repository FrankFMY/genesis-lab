using Law=array<int,5>;
struct Table{unsigned char dest[5][32];};
vector<Table> tv;
vector<Law> laws;
void candidates(int k,int a,Law F){
 if(k==4){
    int g[32]={};Table t;
    for(int x=0;x<32;x++)for(int i=0;i<5;i++){
       int z=x&~(1<<i);
       if(z&&(z&~F[i])==0)g[x]|=1<<i;
       t.dest[i][x]=z|(g[x]&(1<<i));
    }
    for(int x=0;x<32;x++)for(int y=0;y<x;y++)
       if(!((x^y)&~(g[x]^g[y])))return;
    tv.push_back(t);laws.push_back(F);
    return;
 }
 for(int z=0;z<3;z++){
   Law u=F;if(z==1)u[k]|=1<<a;if(z==2)u[a]|=1<<k;
   if(a==4)candidates(k+1,k+2,u);else candidates(k,a+1,u);
 }
}
void prepare(){
 candidates(0,1,{});
 vector<int> idx(tv.size());iota(idx.begin(),idx.end(),0);
 auto score=[](int j){int s=0;for(int u:laws[j])s+=__builtin_popcount(u)*10+(__builtin_popcount(u)==2);return s;};
 stable_sort(idx.begin(),idx.end(),[&](int a,int b){return score(a)>score(b);});
 auto tc=tv;auto lc=laws;
 for(int k=0;k<int(tv.size());k++){tv[k]=tc[idx[k]];laws[k]=lc[idx[k]];}
 cerr<<"checked laws "<<laws.size()<<endl;
}
struct Record{
 unsigned long long pass=0,miss=0,first24=0,first500=0;
 int id=-1,start=0,left=0;
 string witness,other;
};
vector<Record> summary;
inline void check(int block,const char*w,int len){
 Record& r=summary[block];r.pass++;
 for(int j=0;j<int(tv.size());j++){
    const Table&t=tv[j];
    // Map the whole initial cube. The first update pairs the two endpoints.
    int first=w[0]-'A';
    for(int x=1;x<32;x++)if(!(x&(1<<first))){
       int z=t.dest[first][x];
       for(int u=1;u<len&&z;u++)z=t.dest[w[u]-'A'][z];
       if(z){
          if(j<24)r.first24++;
          if(j<500)r.first500++;
          if(r.id==-1||j>r.id){r.witness=string(w,len);r.id=j;r.start=x;r.left=z;}
          return;
       }
    }
 }
 r.miss++;if(!r.other.size())r.other=string(w,len);
}

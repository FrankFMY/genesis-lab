#define main formation_program
#include "forming.cpp"
#undef main
int main(){
 ifstream in("results/selected.txt");
 ofstream out("results/basins.csv");
 out<<"case,cycle_min,period,natural,fixed,is_original\n";
 string name;
 while(in>>name){
    U entry;in>>entry;Law A={};
    for(int i=0;i<24;i++){int f;in>>f;for(int j=0;j<8;j++)A.b[j]|=((f>>j)&1u)<<i;}
    vector<Law> laws;
    while(true){Law z=A;if(!A.move())break;laws.push_back(z);}
    vector<int> h(D+1,-1);vector<U> path;
    struct Component{U head,period,cnt,nat;};
    vector<Component> parts;
    for(U x=0;x<=D;x++){
       if(h[x]!=-1)continue;
       path.clear();U y=x;
       while(h[y]==-1){path.push_back(y);h[y]=-2;y=A.apply(y);}
       int c=h[y];
       if(c==-2){
         auto it=find(path.begin(),path.end(),y);
         c=parts.size();parts.push_back({*min_element(it,path.end()),U(path.end()-it),0,0});
       }
       parts[c].cnt+=path.size();for(U v:path)h[v]=c;
    }
    for(U x=0;x<=D;x++){
       U z=x;for(auto&f:laws)z=f.apply(z);parts[h[z]].nat++;
    }
    for(int j=0;j<(int)parts.size();j++){
      auto&c=parts[j];out<<name<<","<<c.head<<","<<c.period<<","<<c.nat<<","<<c.cnt<<","<<(h[entry]==j)<<"\n";
    }
 }
}

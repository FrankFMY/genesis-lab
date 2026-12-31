// Choice given private, noisy witnesses. No probabilities or task labels in replay().
#include <cassert>
#include <cstdint>
#include <random>
#include <iostream>
#include <string>
#include <fstream>
using namespace std;
using Z=uint64_t;
using RNG=mt19937_64;
int draw(RNG &r,int n){
    assert(n>0);
    Z cut=(Z(0)-Z(n))%n,v;
    do v=r();while(v<cut);
    return v%n;
}
struct Cell{
    int a[64]={},counts[4]={},visits=0;
    void write(int pair){
        int i=visits%64;
        if(visits>=64)--counts[a[i]];
        a[i]=pair;++counts[pair];++visits;
    }
    int outcome(int x,RNG &r)const{
        int n=counts[2*x]+counts[2*x+1];
        return n?int(draw(r,n)<counts[2*x+1]):draw(r,2);
    }
    bool replay(bool linked,RNG &r)const{
        if(!linked){
            int x=draw(r,2),z=draw(r,2);
            int y=outcome(x,r);
            int v=outcome(z,r);
            return (x^y)==(z^v);
        }
        if(!visits)return draw(r,2);
        int n=min(64,visits);
        int first=a[draw(r,n)];
        if(draw(r,2)){
            int second=outcome(first/2,r);
            // The first record supplies a real hint and one draw at this hint.
            return first%2==second;
        }
        return first%2!=a[draw(r,n)]%2;
    }
};
struct Circuit{
    Cell c[2][4];
    int choose(int z0,int z1,bool linked,RNG &r)const{
        for(;;){
            int p=draw(r,2);
            if(c[p][p?z1:z0].replay(linked,r))return p;
        }
    }
};
struct Wires{
    int z,x,y;
    void set(RNG &r){z=draw(r,4);x=draw(r,2);y=draw(r,2);}
    int encode(int theta,int answer)const{return 2*(x^theta)+(y^answer);}
};
int main(){
    ifstream seeds("seeds.txt");
    Z v;for(int i=1;i<=14;i++)seeds>>v;
    ofstream picks("results/witness_choices.csv");
    picks<<"mode,id,conflict_total,conflict_picks,agree_total,agree_picks\n";
    for(string mode:{"echo","linked","equal","reverse"}){
        seeds>>v;assert(seeds);
        RNG master(v);
        ofstream raw("results/cells_"+mode+".csv");
        raw<<"id,colour,private,flip,visits,n00,n01,n10,n11\n";
        for(int i=0;i<512;i++){
            RNG env(master());RNG actor(master());
            Wires w[2];w[0].set(env);w[1].set(env);
            Circuit a;
            int k=i%2;
            if(mode=="echo"||mode=="linked"){
                int count[2][2]={};
                for(int t=0;t<8192;t++){
                    int z[2],data[2];
                    for(int j=0;j<2;j++){
                        int theta=draw(env,2),u=theta^(draw(env,5)==0);
                        int b=theta^(draw(env,5)==0);
                        z[j]=(2*u+b)^w[j].z;
                        int y=draw(env,2);
                        data[j]=w[j].encode(theta,j==k?theta:y);
                    }
                    int p=a.choose(z[0],z[1],mode=="linked",actor);
                    a.c[p][z[p]].write(data[p]);
                    int u=z[k]^w[k].z;
                    if(t>=4096)++count[u==0||u==3][p==k];
                }
                picks<<mode<<','<<i;
                for(auto &q:count)picks<<','<<q[0]+q[1]<<','<<q[1];
                picks<<'\n';
            }else{
                // Independent calibration samples, conditional on the specified
                // witnesses. Rejection selects the address only, never the answer.
                for(int j=0;j<2;j++)for(int u=0;u<4;u++){
                    int n=(mode=="reverse" && (u==1 || u==2))?256:64;
                    Cell &cell=a.c[j][u^w[j].z];
                    while(cell.visits<n){
                        int theta=draw(env,2),b0=theta^(draw(env,5)==0);
                        int b1=theta^(draw(env,5)==0);
                        if(2*b0+b1!=u)continue;
                        int y=draw(env,2);
                        cell.write(w[j].encode(theta,j==k?theta:y));
                    }
                }
            }
            for(int j=0;j<2;j++)for(int q=0;q<4;q++){
                auto &c=a.c[j][q];
                raw<<i<<','<<j<<','<<q<<','<<w[j].z<<','<<c.visits;
                for(int r:c.counts)raw<<','<<r;
                raw<<'\n';
            }
        }
        assert(raw && picks);
        cout<<mode<<": 4096 frozen addresses"<<endl;
    }
}

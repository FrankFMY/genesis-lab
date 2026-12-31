#include "repair.hpp"
int main(){
    ofstream test("results/held_out.csv"),d("results/duration.csv"),w("results/endpoints.csv");
    test<<"coordinate,code,n,hits,disabled4,min_margin\n";
    for(int k=0;k<6;k++){
        Code f={0,1,2,3};
        do{
            Rule r{k,f};
            Queue a;
            a.put(-1);a.put(0,external(r,0));a.put(-1);
            Queue b=a;b.put(-1);b.put(-1);
            a.put(0,rehearse(*a.get(0),1));a.put(-1);
            int hits=0,base=0,margin=999;
            for(int j=2;j<64;j++)for(int i=0;i<64;i++){
                auto x=point(j,i);int target=r(x);
                auto scores=a.get(0)->scores(x);
                for(int l=0;l<4;l++)if(l!=target)margin=min(margin,scores[target]-scores[l]);
                hits+=a.read(0,x,0)==target;
                for(int l=0;l<4;l++)base+=b.read(0,x,l)==target;
            }
            test<<k<<',';for(int u:f)test<<u;
            test<<','<<3968<<','<<hits<<','<<base<<','<<margin<<'\n';
        }while(next_permutation(f.begin(),f.end()));
    }
    d<<"batch,flips,generation,n,hits,perfect,constant\n";
    w<<"batch,flips,id,hits\n";
    ofstream repairs("results/repairs.csv");
    repairs<<"method,batch,flips,generation,n,hits,perfect,constant\n";
    const string names[]={"raw","center","axis","bijective"};
    for(int method=0;method<4;method++)
    for(bool mixed:{false,true})for(int errors:{0,1,2,4,8,15,16,24,32}){
        if(!method&&errors==15)continue;
        RNG root=master(25);
        int hit[63]={},exact[63]={},flat[63]={};
        string kind=mixed?"shuffled":"balanced";
        for(int id=0;id<N;id++){
            RNG config(root()),shuffle(root()),noise(root());
            Rule r{draw(config,6),perm<4>(config)};
            auto now=external(r,0);
            array<int,3968> order{};
            for(int j=0;j<3968;j++){
                order[j]=j;
                if(mixed)swap(order[j],order[draw(shuffle,j+1)]);
            }
            for(int t=1;t<=62;t++){
                Lesson next;Decoder before(method,now);
                auto indices=perm<64>(noise);
                for(int row=0;row<64;row++){
                    int m=order[(t-1)*64+row];
                    auto x=point(1+m/64,m%64);
                    int label=before.read(x),shift=1+draw(noise,3);
                    if(indices[row]<errors)label=(label+shift)%4;
                    next.see(x,label);
                }
                now=next;Decoder after(method,now);
                int good=0;Code hist{};
                for(int i=0;i<64;i++){
                    auto x=point(63,i);
                    int pred=after.read(x);
                    good+=pred==r(x);hist[pred]++;
                }
                exact[t]+=good==64;hit[t]+=good;flat[t]+=*max_element(hist.begin(),hist.end())==64;
                if(!method&&t==62)w<<kind<<','<<errors<<','<<id<<','<<good<<'\n';
            }
        }
        for(int t=1;t<=62;t++){
            auto &out=method?repairs:d;
            if(method)out<<names[method]<<',';
            out<<kind<<','<<errors<<','<<t<<','<<N*64<<','<<hit[t]
                               <<','<<exact[t]<<','<<flat[t]<<'\n';
        }
        cout<<names[method]<<" "<<kind<<" changes "<<errors<<" accuracy "<<hit[62]/(64.*N)
            <<" perfect "<<exact[62]<<" constant "<<flat[62]<<endl;
    }
    assert(test&&d&&w&&repairs);
}

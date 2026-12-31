#include "selector.hpp"
constexpr int T=16384;
enum Policy{tv,fair,coin,alwaysW,alwaysN,alwaysE,oracle};
struct Mode{
    string name;
    Policy policy=tv;
    int slips=1;
};
int main(){
    ofstream s("results/option.csv"),life("results/option_starts.csv"),cur("results/option_bins.csv"),
        log("results/option_history.csv"),test("results/frozen.csv"),paired("results/option_twin.csv");
    s<<"mode,conflict,"<<fields;cur<<"conflict,end,"<<fields;
    life<<"id,conflict,"<<fields;
    test<<"mode,conflict,n,W6,E6,N6\n";
    log<<"step,address,button,record,role,B,C,X,X2,S,T,guess,new_guess\n";
    paired<<"mode,n,actions,records\n";
    static unsigned char twin[N][T];
    for(Mode spec:initializer_list<Mode>{{"main"},{"fair",fair},{"collision",coin},{"only_W",alwaysW},
                 {"only_N",alwaysN},{"only_E",alwaysE},{"informed",oracle},{"pooled"},{"passive"},{"jam"},
                 {"noise"},{"recode"},{"free_noise"},{"free_perfect"},{"blocked"},{"slip0",tv,0},
                 {"slip2",tv,2},{"slip4",tv,4},{"slip8",tv,8},{"perfect_copy"}}){
        string m=spec.name;
        bool mainrun=m=="main",pooled=m=="pooled",jam=m=="jam",passive=m=="passive",
            noise=m=="noise",recode=m=="recode",useless=m=="free_noise",perfect=m=="free_perfect",
            blocked=m=="blocked",copy=m=="perfect_copy";
        auto rng=master(5);
        Stats all[2],bin[2][15];Triple frozen[2]{};
        int same=0,records=0;
        for(int id=0;id<N;id++){
            RNG cfg(rng()),world(rng()),act(rng());
            Device dev(cfg);Readout<128> learner;Stats local[2];
            int h=0;
            for(int t=1;t<=T;t++){
                while(t>(1<<h))++h;
                U v=world();
                int truth=v&1,b=truth^int(((v>>1)&3)==0),c=truth^int(((v>>3)&3)==0);
                int context=pooled?0:((2*b+c)^dev.mask);
                int diff=b!=c,a=0;
                switch(spec.policy){
                    case tv:a=learner.pick(context,act);break;
                    case coin:a=choose(learner.cell[context],act);break;
                    case fair:a=draw(act,3);break;
                    case alwaysW:a=dev.button(0);break;
                    case alwaysN:a=dev.button(2);break;
                    case alwaysE:a=dev.button(1);break;
                    case oracle:a=dev.button(diff?0:2);break;
                }
                int k=dev.role[a],selector=draw(world,5),r=draw(world,25);
                int w=noise?int((v>>10)&1):truth^int(((v>>5)&3)==0);
                if(recode)w^=1;
                int e=selector==0?b:selector==1?c:int((v>>7)&1);
                int e2=passive?e:e^int(selector<2);
                if(jam)e=e2=0;
                if(copy){e=b;e2=1-b;}
                // T is generated from a fresh fair reading, preserving the reading
                // path exactly as its unobserved accuracy changes.
                int fresh=(v>>8)&1,guess=(v>>9)&1;
                int x=k==0?w:k==1?e:fresh;
                int verdict=(blocked||k==2||!diff)?b:x;
                int new_guess=k==2?x:guess;
                int xp=k==0?w:k==1?e2:fresh^int(r<spec.slips);
                int record=(2*x+xp)^dev.code[a];
                learner.cell[context][a].put(record);
                int target=fresh^int(int((v>>11)&7)>=(useless?4:perfect?8:5));
                if(mainrun){
                    twin[id][t-1]=4*a+record;
                    if(!id)log<<t<<','<<context<<','<<a<<','<<record<<','<<k<<','<<b<<','<<c<<','
                              <<x<<','<<xp<<','<<truth<<','<<target<<','<<verdict<<','<<new_guess<<'\n';
                }
                same+=a==twin[id][t-1]/4;records+=record==twin[id][t-1]%4;
                auto add=[&](Stats &o){o.add(k,b,verdict,truth,target==new_guess);};
                if(mainrun)add(bin[diff][h]);
                if(t>T/2){add(all[diff]);add(local[diff]);}
            }
            if(mainrun)for(int d:{0,1}){
                life<<id<<','<<d<<',';local[d].emit(life);
            }
            // Frozen probe always reads the greedy TV response, before exploration.
            if(spec.policy==tv)for(int j=0;j<4;j++){
                auto z=learner.greedy(pooled?0:(j^dev.mask));
                for(int a=0;a<3;a++)frozen[(j/2)^(j%2)][dev.role[a]]+=z[a];
            }
        }
        for(int d:{0,1}){
            s<<m<<','<<d<<',';all[d].emit(s);
            if(mainrun)for(int h=0;h<15;h++){cur<<d<<','<<(1<<h)<<',';bin[d][h].emit(cur);}
            if(spec.policy==tv){
                test<<m<<','<<d<<','<<2*N;
                for(int k:frozen[d])test<<','<<k;
                test<<'\n';
            }
        }
        paired<<m<<','<<N*T<<','<<same<<','<<records<<'\n';
        cout<<m;
        for(auto &r:all)cout<<" W "<<double(r.count[0])/r.n<<" N "<<double(r.count[2])/r.n;
        cout<<" joint "<<double(all[0].right+all[0].other+all[1].right+all[1].other)/(N*T)<<endl;
    }
    assert(s&&cur&&log&&life&&test&&paired);
}

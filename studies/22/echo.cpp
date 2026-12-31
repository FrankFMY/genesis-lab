#include "actor.hpp"
int group_of(const Point &p){
    auto [x,y,z,u,v,w]=p;
    return (u-x-y+8)%4+4*((v-y-z+8)%4)+16*((w-x-z+8)%4);
}
void neighbours(Point &x,Point &q,RNG &e){
    int axis=draw(e,6),delta=1+draw(e,3);
    // Keep the axis and mutation fixed through rejection. Base coordinates
    // are uniform independently of the group, for every axis and delta.
    do{
        int g=2+draw(e,62);
        x=point(g,draw(e,64));q=x;q[axis]=(q[axis]+delta)%4;
    }while(group_of(q)<2);
}
int main(){
    ofstream s("results/echo.csv"),life("results/echo_starts.csv"),
        ex("results/echo_history.csv"),curve("results/echo_bins.csv");
    const string fields="n,P,N,R,hits,asks_P,right_P,off_P,off_hits\n";
    s<<"mode,block,side,"<<fields;curve<<"block,side,end,"<<fields;
    life<<"mode,id,p0,p1,p2,late,hits,off_hits,ask,right,off\n";
    ex<<"t,button,symbol,role,topic,read,second,truth,loss,noise\n";
    Rule rule[144];Lesson lessons[2][144];
    for(int a=0;a<6;a++){
        Code f={0,1,2,3};int b=24*a;
        do{
            rule[b]={a,f};
            for(int j:{0,1})lessons[j][b]=external(rule[b],j);
            b++;
        }while(next_permutation(f.begin(),f.end()));
    }
    for(string m:{"main","fair","collision","independent","missing","twist","jam","fabricated","fabricated_collision","no_demand"}){
        bool mainrun=m=="main",missing=m=="missing",twist=m=="twist",jam=m=="jam",
             collision=m=="collision"||m=="fabricated_collision",fake=m=="fabricated"||m=="fabricated_collision",
             unrelated=m=="independent";
        int rate=m=="fair"?4:1;
        Row demand=m=="no_demand"?Row{0,4,3}:Row{4,2,1};
        RNG seeds=master(26);
        Tally sum[3][2],bin[3][2][11];
        for(int id=0;id<N;id++){
            RNG config(seeds()),env(seeds()),act(seeds());
            auto buttons=perm<3>(config),jcode=perm<3>(config);
            Code z[3],y[3];for(int j=0;j<3;j++){z[j]=perm<4>(config);y[j]=perm<4>(config);}
            Brain actor;Tally start[3][2];
            for(int b=0;b<3;b++){
                int k=0;
                for(int t=1;t<=T;t++){
                    while(t>(1<<k))++k;
                    for(int cue=0;cue<2;cue++){
                        int side=cue^(id%2)^(b==1);
                        Row laws{draw(env,144),draw(env,144),draw(env,144)};
                        Queue mem;
                        mem.put(2,lessons[0][laws[2]]);mem.put(-1);mem.put(0,lessons[0][laws[0]]);mem.put(-1);
                        int a=actor.choose(cue,act,rate,collision);
                        int selected=buttons[a];
                        if(selected)mem.put(selected,lessons[1][laws[selected]]);
                        else if(missing)mem.put(-1);
                        else mem.put(0,rehearse(*mem.get(0),1,twist));
                        if(!side)mem.put(-1);
                        int j=topic(env,demand);Point x,q;neighbours(x,q,env);
                        int other=2+draw(env,62),index=draw(env,64);
                        if(unrelated)q=point(other,index);
                        int noise=draw(env,4),dummy=draw(env,4),fiction=draw(env,144);
                        if(fake){noise=rule[fiction](x);dummy=rule[fiction](q);}
                        int read=mem.read(j,x,noise),second=mem.read(j,q,dummy);
                        if(jam&&!j&&!selected)read=second=0;
                        if(side)mem.put(-1);
                        // Only two internal responses and the requested topic are observed.
                        int msg=16*jcode[j]+4*z[j][read]+y[j][second];
                        actor.q[cue][a].receive(msg);
                        // This line and the rest of the episode are instruments only.
                        int truth=rule[laws[j]](x);
                        int blocked=(!j&&!selected)?(side?lessons[0][laws[0]].read(x):noise):read;
                        if(mainrun&&!id)ex<<2*(b*T+t-1)+cue<<','<<a<<','<<msg<<','<<selected
                            <<','<<j<<','<<read<<','<<second<<','<<truth<<','<<1-side<<','<<noise<<'\n';
                        auto add=[&](Tally &v){v.add(selected,j,truth,read,blocked);};
                        if(mainrun)add(bin[b][side][k]);
                        if(t>T/2){add(sum[b][side]);add(start[b][side]);}
                    }
                }
            }
            life<<m<<','<<id;
            int late=0,hit=0,off=0,n=0,r=0,d=0;
            for(int b=0;b<3;b++){
                auto &e=start[b][0];auto &f=start[b][1];
                life<<','<<e.x[0]-f.x[0];late+=f.x[0];hit+=e.hits;off+=e.alloff;
                n+=e.asks;r+=e.right;d+=e.off;
            }
            life<<','<<late<<','<<hit<<','<<off<<','<<n<<','<<r<<','<<d<<'\n';
        }
        int hi=0,lo=0,hits=0;
        for(int b=0;b<3;b++)for(int l=0;l<2;l++){
            s<<m<<','<<b<<','<<l<<',';sum[b][l].emit(s);
            if(mainrun)for(int k=0;k<11;k++){
                curve<<b<<','<<l<<','<<(1<<k)<<',';bin[b][l][k].emit(curve);
            }
            if(l)lo+=sum[b][l].x[0];
            else {hi+=sum[b][l].x[0];hits+=sum[b][l].hits;}
        }
        double den=3*N*(T/2);
        cout<<m<<" early "<<hi/den<<" late "<<lo/den<<" hits "<<hits/den<<endl;
    }
    assert(ex&&curve&&s&&life);
}

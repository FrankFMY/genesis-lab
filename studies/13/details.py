"""Interventions, holdouts, D-level transfer vs C+, outcome persistence, scheduling."""
from identity import *
from schedule import *
def canonical():
    a=read('quick.csv');b=read('follow.csv')
    i=random.Random(885881386).choice([r['ix']for r in b if r['two']in (6,9)and r['contrast']==2])
    P,M=decode(a[i]); trials=[]
    for g,h in [(1,0),(2,2)]:
        for j in (1,2):
            for d in (1,2,3,4,5,6,7,8):
                step=lambda x:move(*x,0,P,M)[:2]
                u=step((g^j,h));x=history(u,step,d-1)[-1];v=step((x[0]^j,x[1]))
                branches=[history((q,v[1]),step,20)[-1] for q in range(4)]
                trials.append(dict(G=g,token=j,gap=d,after1=u,pre=x,after2=v,final=history(v,step,20)[-1],destinations=branches))
    save('rewrite.json',dict(ix=i,P=P,M=M,tests=trials))
    print('rewrite',i,[(r['G'],r['token'],r['gap'],r['final']) for r in trials if r['G']!=r['final'][0]])
def intervene():
    a=read('observed.csv');data=[];rows=[]
    for r in a:
        P,M=table(r['P'],3,4,5),table(r['M'],5,5,5)
        for m in (0,1):
            st=lambda x:move(*x,m,P,M)[:2]
            for root in [r['u'+str(m)],r['v'+str(m)]]:
                g,h=root%4,root//4
                for bit in (1,2):
                    x=(g^bit,h)
                    u=st(x)
                    if u[0]==g:continue
                    y=move(*x,m,P,M,route(bit,m))[:2];assert y[0]==g
                    def win(v):
                        tail,cyc,_=orbit(v,st,21);assert cyc
                        return int(cyc==[(g,h)]),int(all(w[0]!=g for w in cyc))
                    n,b=win(y)
                    data.append(dict(ix=r['ix'],m=m,g=g,h=h,bit=bit,normal=win(u)[0],other=n,away=b,other_motion=win((g,u[1]))[0],other_memory=win((u[0],y[1]))[0]))
    write('crossed.csv',data)
    for t in (data,[r for r in data if r['away']]):
        print('cross',len(t),Counter((v['other_motion'],v['other_memory'])for v in t))
    r=a[13]
    P,M=table(r['P'],3,4,5),table(r['M'],5,5,5)
    info=dict(r=r,P=P,M=M)
    tabs,sett=bind(P,M)
    info['isolated']=[dict(m=m,q=q,path=history((q,4),lambda x:move(*x,m,P,M)[:2],8))for m,q in product(range(2),(0,3))]
    info['timing']=[];graphrows=[]
    for m,n,s in product(range(2),range(2),(0,3)):
        for policy in ('AB','BA','AABB','ABBA','sim'):
            x=(s,4,4);seen={};path=[];t=0
            while x not in seen:
                seen[x]=t;path.append(x)
                for command in ([2] if policy=='sim'else ['AB'.index(z) for z in policy]):
                    x=transitions(P,M,m,n,x)[command]
                t+=1
            r0=rest(P,M,m,n,x)
            rows.append(dict(m=m,n=n,s=s,policy=policy,stable=int(r0),tail=seen[x],period=t-seen[x],q=x[0],hA=x[1],hB=x[2]))
            if (m,n,s)==(0,1,3):info['timing'].append(dict(method=policy,rest=r0,cycle=seen[x],path=path))
    info['rounds']=trace((tabs,sett),0,1,3,False,True)[1]
    pool,links,term,reach=graph(P,M,0,1,3);assert reach==set(pool)
    dist={x:0 for x in term}
    while len(dist)<len(pool):
        d0=dict(dist)
        for x in pool:
            if x not in d0 and any(y in d0 for y in links[x]):dist[x]=min(d0[y] for y in links[x]if y in d0)+1
    code=lambda x:x[0]+4*x[1]+20*x[2]
    for x in pool:graphrows.append(dict(state=code(x),q=x[0],hA=x[1],hB=x[2],nextA=code(links[x][0]),nextB=code(links[x][1]),distance=dist[x]))
    info['random']=solve(P,M,0,1,3,F(1,2))
    print(info['random'],max(dist.values()),info['timing'][2])
    write('order13.csv',rows);write('graph13.csv',graphrows)
    save('pair13.json',info)
def transfer():
    allrules=read('dual.csv')
    c={(r['P'],r['M'])for r in allrules if r['merge']}
    passes=set();types=Counter();found=[]
    for r in read('transfer.csv'):
        p,w=decode(r)
        # Reconstruct the eight relabelings commuting with mirror.
        for a,b in product(range(4),repeat=2):
            if a//2==b//2:continue
            u=[a,reflect(a),b,reflect(b),4];P=[p[u.index(j)] for j in range(5)]
            M=[[u[v]for v in w[u.index(j)]]for j in range(5)]
            id=number(P,3),number(M,5)
            assert id not in passes;passes.add(id)
            steps,settle=bind(P,M)
            labels={}
            for m,(dest,tags)in enumerate(settle):
                for i in [16,19]:
                    h=dest[i]//4;g=dest[i]%4
                    labels[h]=(g,m)
            assert len(labels)==4
            wrong=0
            for m in (0,1):
                for q in (0,3):
                    a0,h,_,_=move(q,4,m,P,M)
                    g0=settle[m][0][16+q]%4
                    assert labels[h][0]==g0
                    wrong+=labels[h][1]!=m
            for h,(g,m)in labels.items():
                for j,v in enumerate(M[h]):
                    assert labels[v][0]==g
                    assert (labels[v][1]==m if j==0 else labels[v][1]==int(j in (2,3)))
            key=(int(P[4][1]!=0),wrong);types[key]+=1
            assert (id in c)==(key==(1,0))
            found.append(dict(P=id[0],M=id[1],neutral_active=key[0],delayed=wrong,alsoC=int(id in c)))
    assert c<=passes
    print('equivalence',len(passes),types);write('revealed.csv',found)
def main():
    canonical();intervene();transfer()
    r=next(r for r in read('strong4.csv') if r['f']==38642 and r['g']==19770 and r['orbitloss']==15)
    r={k:v for k,v in r.items()if k in 'n f g s0 z0 s z i d j t cost'.split()}
    save('four.json',trycase(r)[1]);write('all256.csv',survey(r))
if __name__=='__main__':main()

from follow import *
import random
def bind(P,M):
    steps=[];settlements=[]
    for m in (0,1):
        nexts=[move(q,h,m,P,M)for h in range(5)for q in range(4)]
        dest=[]
        for i in range(20):
            x=i
            for _ in range(20):
                q,h,a,e=nexts[x];z=4*h+q
                if x==z:break
                x=z
            else:z=-1
            dest.append(z)
        tags=[-1]*5
        for h in range(5):
            store=set(dest[4*h:4*h+4])
            if len(store)==1:
                z=next(iter(store))
                if z in (dest[16],dest[19]):tags[h]=z
        steps.append(nexts);settlements.append((dest,tags))
    return steps,settlements
def trace(arr,m,n,s,sync=False,show=False):
    tabs,settled=arr
    a,b=tabs[m],tabs[n];(da,za),(db,zb)=settled[m],settled[n]
    u,v=da[16+s],db[16+(s^3)]
    conflict=(u%4==v%4)
    seen={};x=s;p=q=4;strict0=strict1=mark0=mark1=0;data=[]
    while (x,p,q) not in seen:
        seen[x,p,q]=len(seen)
        y,h,c,e=a[4*p+x]
        j=3^(x if sync else y)
        _,k,d,f=b[4*q+j]
        if show:data.append(dict(q=x,hA=p,hB=q,tagA=za[p],tagB=zb[q],seenB=j,cmdA=c,cmdB=d,eA=e,eB=f))
        if (h,k,c,d)==(p,q,0,0):break
        x1=y^f
        # A previous registered full point counts at either side of one's own update.
        strict0|=(4*p+x==u or 4*h+y==u)
        strict1|=(4*q+j==v or 4*k+(j^f)==v)
        mark0|=(za[p]==u or za[h]==u)
        mark1|=(zb[q]==v or zb[k]==v)
        x,p,q=x1,h,k
    else:
        return (int(conflict),0,0,0,0,0,len(seen)-seen[x,p,q],len(seen)),data
    ok=(za[p]==4*p+x and zb[q]==4*q+(3^x))
    changed=int(x!=u%4)+2*int((3^x)!=v%4) if ok else 0
    switch=changed&(mark0+2*mark1)
    strict=changed&(strict0+2*strict1)
    return (int(conflict),int(ok),changed,switch,strict,int(ok and x==u%4),0,len(seen)-1),data
def scenarios():return list(product([0,1],[0,1],[0,3]))
def main():
    rows=[];examples=[];quick=read('quick.csv');counts=defaultdict(Counter)
    flags=read('follow.csv')
    for ix,r in enumerate(quick):
        P,M=decode(r)
        tabs=bind(P,M)
        for sync in (0,1):
            masks=Counter()
            for j,(m,n,s)in enumerate(scenarios()):
                (c,ok,d,u,v,w,p,t),_=trace(tabs,m,n,s,sync)
                for k,cond in enumerate([c,c and ok,c and u,c and v,c and ok and w,not c and ok,not c and d,not c and v,p>0]):
                    if cond:masks[k]|=1<<j
                z=counts[sync,m,n,s]
                for k,cond in enumerate([c,ok,c and ok,c and u,c and v,c and ok and w,not c and ok,not c and d,not c and v,p>0]):
                    z[k]+=int(bool(cond))
                if not sync and c and v:examples.append((ix,j,v,t))
            rows.append(dict(ix=ix,sync=sync,**{k:masks[h] for h,k in enumerate(names)}))
    write('joint.csv',rows)
    summary=[]
    for (sync,m,n,s),k in counts.items():
        summary.append(dict(sync=sync,m=m,n=n,q=s,**{h:k[j]for j,h in enumerate(names[:1]+['rest']+names[1:])}))
    write('scenarios.csv',summary)
    for sync in(0,1):
        print(sync,[(k,sum(bool(r[k])for r in rows if r['sync']==sync),sum(r[k].bit_count()for r in rows if r['sync']==sync)) for k in names])
    if examples:
        z=[v for v in examples if rows[2*v[0]+1]['conflict_strict']&(1<<v[1])]
        print('examples',len(examples),len(z))
        ix,j,v,t=random.Random(4047793732).choice(z or examples)
        m,n,s=scenarios()[j]
        P,M=decode(quick[ix])
        u=dict(ix=ix,j=j,switch=v,rounds=t,m=m,n=n,q=s,P=P,M=M,history=trace(bind(P,M),m,n,s,False,True)[1],sync=trace(bind(P,M),m,n,s,True,True)[1])
        save('example_pair.json',u)
        print(ix,j,v,t,'strong',sum(bool(rows[2*k]['conflict_rest'])for k,r in enumerate(flags)if r['transfer']))
names=['conflict','conflict_rest','conflict_switch','conflict_strict','conflict_A','compatible','bothchange','compat_strict','unsettled']
if __name__=='__main__':main()

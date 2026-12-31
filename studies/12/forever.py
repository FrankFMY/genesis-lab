"""For a prescribed guard, exact autonomous histories stop at first injury or a repeated state."""
from model import *
def Gcases():return [dict(a=i,**v) for i in [0,1] for v in read(f'G{i}.csv')]
def Ccases():return [dict(a=i,**v) for i in [0,1] for v in read(f'C{i}.csv') if v['sign']==1]
def inspect(r):
    f,g=r['f'],r['g'];st=lambda x:go(x,f,g)
    base=history(canon(r),st,32);a=base[-1]
    T=r['target']
    def analyse(w):
        seen={};path=[]
        while w not in seen and shape(w)==T:
            seen[w]=len(seen);path.append(w);w=st(w)
        return path,seen.get(w,-1)
    base,t=analyse(a)
    out=[];cg='active' in r
    row=dict(key=code(r),f=f,g=g,tail=t,period=len(base)-t if t>=0 else 0)
    options=([('s',j) for j in range(6,15)]+[('z',j) for j in range(5,16)]) if cg else [('s',j) for j in range(5,16)]
    live=diff=passmask=never=0
    if cg:
        active=0
        for inside,outside in [(0,15),(4,5)]:
            if len({v[0]>>outside&1 for v in history(a,st,30)})!=2:continue
            sets=[]
            for b in (0,1):
                u=(a[0]&~(1<<outside))|(b<<outside)
                sets.append({z for z in (0,1) if direct((u,z<<inside),f,g)[0]>>inside&1==T>>inside&1})
            if len(sets[0])==len(sets[1])==1 and sets[0]!=sets[1]:active|=1<<inside
        assert active==r['active']
    normal=history(a,st,15)
    for k,(layer,j) in enumerate(options):
        x=(a[0]^(1<<j),a[1]) if layer=='s' else (a[0],a[1]^(1<<j))
        path,t0=analyse(x)
        ok=t0>=0 or len(path)>15
        if ok:live|=1<<k
        if t0>=0:never|=1<<k
        if cg:
            alt=history(x,st,15)
            first=next((i for i in range(15 if t0>=0 else min(15,len(path))) if (normal[i][1]^alt[i][1])&active),-1)
            if first>=0:diff|=1<<k
            if ok and first>=0:
                passmask|=1<<k
                u=x;break_at=0
                for l in range(15):
                    u=go(u,f,g,zrep=(u[1]&~31)|(normal[l][1]&31))
                    if shape(u)!=T:break_at=l+1;break
                assert 0 < break_at <= first+1
                out.append(dict(src=layer,position=j,tick=first,fault=break_at,stable=int(t0>=0),pre=t0,period=len(path)-t0 if t0>=0 else 0,trace=alt))
    if cg:
        assert (live,diff,passmask)==(r['natural'],r['different'],r['win'])
        row.update(never=never,safe_need=never&passmask if t>=0 else 0,win=passmask)
    else:
        assert live==2047
        row.update(never=never,all_forever=int(t>=0 and never==2047))
    return row,dict(r=r,stats=row,normal=normal,examples=out)
if __name__=='__main__':
    for typ,src in [('C',Ccases()),('G',Gcases())]:
        a,b=zip(*(inspect(r) for r in src));write(typ+'_infinite.csv',a);save(typ+'_witness.json',b)
        if typ=='G':
            for filt in [511,1048575]:
                z=[r for r in a if r['safe_need']&filt];print(typ,filt,len(z),len(set(r['key'].rsplit('-',1)[0] for r in z)))
                if filt==511: print(sorted(z,key=lambda r: (-int(not r['tail']),-int(r['safe_need']&511).bit_count()))[:4])
        else:print(typ,sum(r['all_forever'] for r in a))

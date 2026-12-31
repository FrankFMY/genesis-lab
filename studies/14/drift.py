from random_order import *
from race import words
def detail(f,seed,gap=0,pub=False):
    item=5*f[seed][0]+(f[3-seed][0]if pub else 0)
    init=(0,0,0,item)
    xs=[init];ids={init:0};adj=[];flips=[];back=defaultdict(list)
    shift=[5*((x//5-gap)%5)+(x%5-gap)%5 for x in range(25)]
    for i,x in enumerate(xs):
        a=[];z=[]
        for y,b,c in edges(x,2,f):
            if gap:y=tuple(sorted(shift[j]for j in y))
            if y not in ids:ids[y]=len(xs);xs.append(y)
            a.append(ids[y]);z.append(b+2*c);back[ids[y]].append(i)
        adj.append(a);flips.append(z)
    p=components(adj,back);target={x for u in p for x in u};d=reverse(target,back)
    assert len(d)==len(xs)
    row=dict(seed=seed+1,gap=gap,shared=int(pub),n=len(xs),classes=len(p),recurrent=len(target),quiet=sum(all(len(set(xs[i]))==1 for i in c)for c in p),flipping=sum(any(any(b&1 for b in flips[i]) for i in c)for c in p),radius=max(d.values()),locked=sum(24 in x for x in xs))
    if not gap and not pub:
        assert target=={i for i,x in enumerate(xs)if 24 in x}
        row['direct']=d[0]
    else:row['direct']=-1
    return row,xs,adj,flips,target
def bounds(adj,z,target):
    # The failure tail bound from the 8-step path alone is loose.
    # Instead use a contraction certificate: upper bound on the worst-case
    # expected remaining time via L-step survival. All bounds rounded outward.
    states=[i for i in range(len(adj)) if i not in target];D=10**14
    def advance(v,skip=False,add=0,ceil=False):
        w=[0]*len(adj)
        for i in states:
            if skip:w[i]=(sum(v[j]if not b&1 else D for j,b in zip(adj[i],z[i]))+11*ceil)//12
            else:w[i]=add+(sum(v[j]for j in adj[i])+11*ceil)//12
        return w
    top=[0 if i in target else D for i in range(len(adj))]
    for j in range(1,10001):
        top=advance(top,ceil=True)
        if max(top)*2<=D:break
    else:raise ValueError('contraction')
    # Upper and lower iterates for probability and time on a labelled graph.
    n=len(adj);lo=[0]*n;tl=lo[:]
    hi=[0 if i in target else D for i in range(n)]
    th=[v*2*j for v in hi]
    for k in range(1,20001):
        lo=advance(lo,True);hi=advance(hi,True,ceil=True)
        tl=advance(tl,add=D);th=advance(th,add=D,ceil=True)
        if (hi[0]-lo[0])<10**5 and (th[0]-tl[0])<10**6:break
    assert 0<=lo[0]<=hi[0]<=D and 0<tl[0]<=th[0] and k<20000
    return dict(block=j,iterations=k,scale=D,pLo=lo[0],pHi=hi[0],tLo=tl[0],tHi=th[0])
def main():
    rows=[];certs=[]
    for rule in [z for z in read('timers')if z['swap']==z['strong']=='1']:
        r,s=decode(rule['r']),decode(rule['s']);f=contact(dict(r=r,s=s,signals=words(r)))
        for g,shared in [(0,False),(0,True),(1,False),(2,False),(3,False),(4,False)]:
            for d in (1,2):
                k,xs,a,b,c=detail(f,d,g,shared);row=dict(rule=rule['s'],**k);print(row,flush=True)
                rows.append(row)
                if not g and not shared:
                    cert=dict(rule=rule['s'],phase=d+1,**bounds(a,b,c));certs.append(cert);print(cert,flush=True)
    write('drift',rows);write('bounds',certs)
if __name__=='__main__':main()

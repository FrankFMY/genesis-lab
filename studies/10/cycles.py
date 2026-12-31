from world import *
def catalogue():
    stats=[];strong=[]
    for n in range(8,17):
        complete=weak=solid=0
        for x in range(1<<n):
            if len(set(local(x,n)))<8:continue
            complete+=1
            y=step90(x,n)
            weak+=fit(y,x,n) is None
            if any(rot(y,k,n)==y and rot(x,k,n)!=x for k in range(1,n)):
                solid+=1
                if n==10:
                    strong.append(x+(y<<10));strong.append(y+(x<<10))
        stats.append(dict(n=n,complete=complete,oriented_radius1=weak,oriented_global=solid))
    write('symmetry.csv',stats)
    return strong
def gf2rank(cols):
    # Elimination of binary columns using the highest occupied coordinate
    piv={}
    for v in cols:
        while v:
            i=v.bit_length()
            if i in piv:v^=piv[i]
            else:piv[i]=v;break
    return len(piv)
def ranks():
    allrows=[]
    for n in range(3,129):
        for t in (1,2,4,8,16,32,64):
            d=math.gcd(n,t)
            dim=2*d if (n//d)%3==0 else 0
            rank=gf2rank([(1<<k)^evolve90(1<<k,t,n) for k in range(n)])
            assert n-rank==dim
            allrows.append(dict(width=n,period_dividing=t,dimension=dim,solution_count=1<<dim))
    write('rank.csv',allrows)
    return len(allrows)
def seam(B):
    n=3*B
    cols=[evolve90(1<<k,B,n)^(1<<k) for k in range(n)]
    rank=gf2rank(cols)
    # image is periodic with period B, explicitly proven by the columns
    assert rank==B and all(rot(x,B,n)==x for x in cols)
    ans={}
    for k in [1,2,3]:
        ok=0
        for idx in combinations(range(n),k):
            a=sum(1<<v for v in idx)
            ok+=int(a==rot(a,B,n))
        ans[k]=dict(total=math.comb(n,k),ok=ok)
    return ans
def field(P,B):
    x=(P<<B)^(P<<(2*B));u=x
    phases=[]
    for t in range(B):
        phases.append(u);u=step90(u,3*B)
    assert u==x
    assert evolve90(P,B,3*B)==x
    return phases
def clock(packets,B):
    n=3*B
    mapping={};rotations={};periods=Counter()
    for p in packets:
        snapshots=field(p,B);periods[len(set(snapshots))]+=1
        for t,s in enumerate(snapshots):
            mapping[p,t]=s
            rotations[p,t]=[rot(s,j,n) for j in range(n)]
            assert rot(s,n//2,n)==snapshots[(t+B//2)%B]
    rows=[]
    for length in sorted(set([1,2,3,4,6,8,12,16,24,32,n])):
        mask=(1<<length)-1
        for know_packet,anchor in product([0,1],repeat=2):
            # exact MAP with uniform starting packet, phase and, if unknown, origin.
            hits=defaultdict(Counter)
            for (p,t),s in mapping.items():
                samples=[s] if anchor else rotations[p,t]
                for x in samples:
                    hits[(p if know_packet else 0,x&mask)][t]+=1
            right=sum(max(v.values()) for v in hits.values())
            total=len(mapping)*(1 if anchor else n)
            rows.append(dict(B=B,observed=length,word_known=know_packet,anchor=anchor,correct=right,total=total,rate=right/total))
    write(f'clocks{B}.csv',rows)
    return dict(periods=dict(periods),global_rows=[s for s in rows if s['observed']==n])
def observer(packets,B):
    n=3*B
    lengths=sorted(set([v for v in (1,2,4,8,12,16,24,32) if v<=B]))
    # Relative internal memory. At t, it contains the last k completed transitions only.
    specs={k:Counter() for k in lengths}
    histogram=Counter()
    for p in packets:
        frames=field(p,B)
        for j in range(n):
            history=[]
            for t,x in enumerate(frames):
                triple=sum(((x>>((j+h)%n))&1)<<(1-h) for h in [-1,0,1])
                y=(frames[(t+1)%B]>>j)&1
                history.append((triple,y))
            m=len(dict(history));histogram[m]+=1
            for k in lengths:
                counts=specs[k]
                for t,(a,b) in enumerate(history):
                    window=(history*2)[B+t-k:B+t]
                    table=dict(window)
                    counts['trials']+=1
                    counts['known']+=a in table
                    counts['keys']+=len(table)
                    counts['wrong']+=a in table and table[a]!=b
                    if len(table)==8:
                        assert sum(v<<i for i,v in table.items())==90
                        counts['full']+=1
    rows=[]
    for k,r in specs.items():
        total=r['trials']
        rows.append(dict(B=B,window=k,trials=total,complete=r['full'],known=r['known'],mistakes=r['wrong'],
                         fraction_complete=r['full']/total,next_accuracy=.5+.5*r['known']/total,mean_keys=r['keys']/total))
    write(f'observer{B}.csv',rows)
    return dict(sites_histogram=dict(histogram),rows=rows)
def cycles(good,strong):
    out=dict(checked=ranks())
    for ps,B in [(good,16),(strong,32)]:
        out[B]=dict(clock=clock(ps,B),observer=observer(ps,B),seam=seam(B),packets=ps)
    return out
if __name__=='__main__':
    a=cycles(training()['correct'],catalogue())
    for b in [16,32]:
        print(a[b]['clock'],a[b]['observer']['sites_histogram'],a[b]['observer']['rows'][-1],a[b]['seam'])

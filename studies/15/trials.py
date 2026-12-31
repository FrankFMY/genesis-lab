"""Access, hidden interventions, auxiliary signals, noisy observations and a separate outside audit."""
from common import *
from experiment import M
def arms(parts):
    a=[];k=0
    for n in parts:
        a.extend([(k+i,k+(i+1)%n)for i in range(n)]);k+=n
    return a
def index(panel):
    return [tuple(j for j,e in enumerate(panel)if i!=j and set(x)&set(e))for i,x in enumerate(panel)]
def signals(panel,seed,ruleid,times):
    f=rule(ruleid);state=[int(i in seed)for i in range(len(panel))]
    adj=index(panel)
    seen=set()
    for _ in range(times):
        key=tuple(state)
        if key in seen and all(s==2 for s in state):break
        seen.add(key)
        new=[f[5*x+sum(state[j]for j in adj[i])] for i,x in enumerate(state)]
        if state==new:break
        state=new
    return [int(x==2) for x in state]
def lead(r,c=0):return 'L' if r[0]>r[1] else 'R' if r[1]>r[0]else '='
def unseen():
    rows=[];rng=random.Random(seeds[2])
    for m in (3,5,7,9):
        n=m*2;parts=[(n,),(m,m)]
        for trial in range(32):
            # Fresh independent arbitrary names on the two panels.
            panels=[]
            for a in parts:
                cols=rng.sample(range(n),n);r=[tuple(cols[i] for i in x)for x in arms(a)]
                rng.shuffle(r);panels.append(r)
            start=rng.randrange(n)
            for i in select():
                for pulse in (0,1):
                    s=[signals(panel,[start] if pulse else [],i,4*n)[start] for panel in panels]
                    for actual,visible,marker in product((0,1),repeat=3):
                        # A cue-only baseline would use marker, which enters no cell.
                        q=lead([s[visible],s[1-visible]])
                        # Outside evaluator only. Real incidence is never passed to the rule separately.
                        value=M(parts[actual^('LR'.index(q))]) if q!='='else ''
                        rows.append(dict(m=m,id=i,trial=trial,initial=pulse,trueSide='LR'[actual],seenSide='LR'[visible],cue='LR'[marker],chosen=q,available=value))
    write('worlds',rows)
def cue():
    rows=[]
    for n in (6,10,14,18):
        for i in select():
            for kind in (0,1):
                p=arms([n]if not kind else [n//2]*2)
                b=signals(p,[0],i,n*4)[0]
                z=sum(signals(p,[0,h],i,n*4)[0]for h in range(1,n))
                rows.append(dict(n=n,id=i,panels=kind+1,baseline=b,extra=z,tries=n-1))
    write('cue',rows)
def probes():
    counts=[];exact=[]
    # Enumerate distinct sets of actual recorded incidents per button,
    # grouped by number of buttons with two outcomes and by empirical edges.
    for n in [3,5,6,7,9,10,12]:
        r=arms((n,));hist=Counter()
        for v in product((1,2,3),repeat=n):
            # button j shares its second endpoint with j+1
            g=sum((1<<j)for j in range(n)if v[j]&2 and v[(j+1)%n]&1)
            hist[g,v.count(3)]+=1
        stats=Counter()
        for mask in sorted({g for g,_ in hist}):
            panel=[tuple(x for flag,x in zip(((j-1)%n,j),e) if mask>>flag&1) for j,e in enumerate(r)]
            bit=signals(panel,[0],4762177,4*n)[0]
            assert bit==int(n%2==0 and mask==2**n-1)
            for two in range(n+1):stats[two,bit]+=hist[mask,two]
        for (u,y),num in sorted(stats.items()):counts.append(dict(n=n,both=u,read=y,patterns=num))
        for t in (1,2,3,4,5,6,8,10):
            ways=2**(n*t)
            m=lambda q:sum(w*(2**t-2)**u for (u,y),w in stats.items()if q==y)
            good=m(1)
            assert m(0)+good==ways
            expected=(2**t-2)**n if n%2==0 else 0
            assert good==expected
            exact.append(dict(n=n,t=t,strict=good,total=ways,P=Fraction(good,ways)))
    write('sampling',counts);write('probes',exact)
def evaluate():
    out=[]
    for m in (3,5,7,9):
        for q in (1,2):
            a=arms([2*m] if q==1 else [m,m])
            v=Counter()
            for h in combinations(a,m):v[len(set().union(*h))]+=1
            assert max(v)==2*m+1-q
            for e in (Fraction(0),Fraction(1,100),Fraction(1,10),Fraction(1,2),Fraction(1)):
                best=(1-e)*max(v)/(2*m)+e/m
                if m<=5:
                    # Independent maximum a posteriori calculation.
                    best2=max(sum(max((1-e)*int(y in a_i)/2+e/(2*m)for a_i in h)for y in range(2*m))/m for h in combinations(a,m))
                    assert best==best2
                out.append(dict(m=m,panels=q,noise=e,guaranteed=(1 if e else m+1-q),bestUnion=max(v),argmax=v[max(v)],success=best))
    write('noise',out)
if __name__=='__main__':unseen();cue();probes();evaluate()

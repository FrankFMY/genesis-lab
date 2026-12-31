"""Small independent checks. Standard Python 3, no imports from the generating scripts."""
from pathlib import Path
import math,csv,itertools as it
from collections import defaultdict,Counter
from fractions import Fraction
R=Path(__file__).parent/'results'
def rows(n):
    with (R/(n+'.csv')).open() as f:return list(csv.DictReader(f))
def strings(n):return it.product([0,1],repeat=n)
def unpack(v,n):return tuple((v>>j)&1 for j in range(n))
def trip(x):return [(x[i-1],x[i],x[(i+1)%len(x)]) for i in range(len(x))]
def run(x,f):return tuple(f>>(4*a+2*b+c)&1 for a,b,c in trip(x))
def match(x,y,r=1):
    d={}
    for i,b in enumerate(y):
        key=tuple(x[(i+j)%len(x)] for j in range(-r,r+1))
        if key in d and b!=d[key]:return None
        d[key]=b
    return d
def ring90(x):return tuple(int(a!=c) for a,b,c in trip(x))
def check_scan():
    # The single impulse first identifies all candidate times and translations.
    hits=set()
    for f in range(256):
        s=(0,)*69+(1,)+(0,)*69
        selected={}
        for t in range(1,65):
            s=run(s,f)
            ids=[j-69 for j,k in enumerate(s) if k!=s[0]]
            if len(ids)==2 and ids[1]-ids[0]>=8:selected[t]=ids
        if not selected:continue
        for word in strings(8):
            x=(0,)*66+word+(0,)*66
            if not selected:break
            for t in range(1,max(selected)+1):
                x=run(x,f)
                if t not in selected:continue
                q=[x[0]]*len(x)
                for off in selected[t]:
                    for i,b in enumerate(word):q[66+off+i]^=b
                if tuple(q)!=x:del selected[t]
        for t,(a,b) in selected.items():hits.add((f,t,a,b))
    assert hits=={tuple(int(r[k]) for k in ('rule','t','a','b')) for r in rows('doubling')}
    print('All elementary laws and 64 offsets in time verified on padded words')
def check_records():
    expected={int(r['packet']):int(r['rule']) for r in rows('records')}
    observed={}
    for x in strings(8):
        if len(set(trip(x)))!=8:continue
        for f in range(256):
            y=run(x,f)
            if match(y,x) is not None:continue
            for first,last in [(x,y),(y,x)]:
                observed[sum(b<<i for i,b in enumerate(first+last))]=f
    assert observed==expected
    for s in rows('symmetry'):
        n=int(s['n']);complete=allr=short=0
        for x in strings(n):
            if len(set(trip(x)))!=8:continue
            complete+=1;y=ring90(x)
            short+=match(y,x)==None
            allr+=match(y,x,n)==None
        assert [complete,short,allr]==[int(s[k]) for k in ['complete','oriented_radius1','oriented_global']]
    print('Unlabelled records, symmetry and direction checked')
def check_cycle():
    # Brute force without rank reduction at small n
    for n in range(3,14):
        states=list(strings(n));x=states[:]
        for t in range(1,17):
            x=list(map(ring90,x))
            if t not in (1,2,4,8,16):continue
            p=sum(u==v for u,v in zip(x,states))
            g=math.gcd(n,t)
            assert p==(4**g if (n//g)%3==0 else 1)
    for r in rows('rank'):
        n,t=int(r['width']),int(r['period_dividing'])
        g=math.gcd(n,t)
        assert int(r['solution_count'])==(4**g if n//g%3==0 else 1)
    for b in (16,32):
        if b==16:ps=[int(r['packet']) for r in rows('records') if r['rule']=='90']
        else:
            ps=[]
            for x in strings(10):
                y=ring90(x)
                if len(set(trip(x)))==8 and match(y,x,10) is None:
                    ps.extend(sum(k<<j for j,k in enumerate(t)) for t in (x+y,y+x))
        covered=0;seen=defaultdict(set);absphase=defaultdict(set)
        for p in ps:
            start=unpack(p,b)+(0,)*(2*b)
            for _ in range(b):start=ring90(start)
            assert start==(0,)*b+unpack(p,b)*2
            x=start; hist=[set() for _ in x]
            for t in range(b):
                absphase[x].add(t)
                seen[min(x[j:]+x[:j] for j in range(len(x)))].add(t)
                for j,q in enumerate(trip(x)):hist[j].add(q)
                x=ring90(x)
            assert x==start
            covered+=sum(len(s)==8 for s in hist)
        assert {len(s) for s in absphase.values()}=={1}
        assert {len(s) for s in seen.values()}=={2}
        assert covered*b==int(rows(f'observer{b}')[-1]['complete'])
    print('Ring equations, clocks, covered triples and all small closed histories checked')
def check_basic():
    orbit=rows('orbits')
    for r in orbit:
        j=int(r['j']);ps=list(map(int,r['packets'].split()))
        for p,target in zip(ps,ps[1:]+ps[:1]):
            x=unpack(p,16)+(0,)*32
            for t in range(16):x=ring90(x)
            seen={};hh=[]
            for t in range(16):
                q=trip(x)[j];hh.append(x[j]);x=ring90(x);seen[q]=x[j]
            f=sum(seen[(a,b,c)]<<(4*a+2*b+c) for a,b,c in strings(3))
            assert f==90
            seq=[hh] if r['mode']=='fixed' else [hh[i:]+hh[:i] for i in range(16)]
            assert min(sum((k<<i) for i,k in enumerate(s)) for s in seq)==target
    for r in rows('waves'):
        k=int(r['round'])
        assert sum(math.comb(k,i)%2 for i in range(k+1))==int(r['physical'])
    for row in rows('bounds_probability'):
        assert int(row['lower_sum'])>0 and int(row['upper_sum'])<int(row['denominator'])
        assert int(row['max_path_upper_1e15'])*(int(row['critical_K'])-1)**int(row['subcritical_block'])<10**15
    for a,b in zip(rows('conventions')[:8],rows('conventions')[8:16]):
        assert all(a[k]==b[k] for k in ('g2','infinite','cyclic','fixed'))
    print('Every closed lineage re-executed from its local readout')
if __name__=='__main__':
    if not __debug__:raise SystemExit('Requires assertions')
    check_scan();check_records();check_cycle();check_basic()

"""Cross-check the exported results without importing run.py. Pure Python 3."""
import math,json,csv,itertools
from fractions import Fraction as Fr
from pathlib import Path
from collections import Counter
if not __debug__:raise SystemExit('Run python without -O')
P=Path(__file__).resolve().parent/'results'
def rows(f):
    with (P/(f+'.csv')).open() as fp:return list(csv.DictReader(fp))
def same(a,b):
    assert abs(float(a)-float(b))<1e-11,(a,b)
R=json.loads((P/'summary.json').read_text())
b=json.loads((P/'boundary.json').read_text())
assert b['open']==dict(resident_correct=49152,assisted_correct=49152,disagreements=0)
assert b['cut']==dict(resident_correct=49152,assisted_correct=24576,disagreements=24576)
book=[int(r['answer_word'],2) for r in rows('memory_book')]
assert len(book)==16
loss=sum(min((u^v).bit_count() for v in book) for u in range(4096))
same(1-loss/49152,R['memory']['best'])
dist=Counter(x.bit_count() for x in range(4096))
for row in rows('memory_bounds'):
    # Fill possible nearest distances starting with every distance-zero pair.
    k=int(row['states']);remain=4096;errors=0
    for j in range(13):
        take=min(remain,dist[j]*k)
        remain-=take;errors+=j*take
    same(row['max_success_bound'],1-errors/49152)
assert R['memory']['paired_mismatch']==0
assert R['memory']['required_at_95']==next(int(r['states']) for r in rows('memory_bounds') if float(r['max_success_bound'])>=.95)
print('1 OK: 49152 probes per implementation and condition, all 4096 memory bounds, best table')
def optimal(w):
    return sum(max(w[x],w[x^511]) for x in range(512))/(2*sum(w.values()))
def recursive(w):
    def correct(x):
        return sum(((x>>(3*j))&7).bit_count()<=1 for j in range(3))>=2
    return sum(v for x,v in w.items() if correct(x))/sum(w.values())
def tree2(num,den,c):
    cond=Counter()
    for bits in range(4096):
        w=bits.bit_count()
        weight=num**w*(den-num)**(12-w)
        v=bits>>3
        for i in range(3):
            if bits&(1<<i):v^=7<<(3*i)
        for mask in range(4):
            k=mask.bit_count()
            cond[v^(511 if k==1 else 0)]+=weight*c**k*(20-c)**(2-k)
    return cond
A=tree2(1,18,0);B=tree2(1,18,1)
tree=rows('tree')
same(optimal(B)-.5,.9**2*(optimal(A)-.5))
same(recursive(B),tree[2]['common']);same(recursive(tree2(1,10,0)),tree[2]['independent'])
same(recursive(tree2(17,162,0)),tree[2]['pilot'])
for r in rows('shared_sweep'):
    c=float(r['shared']);p=float(r['private'])
    same(c+p-2*p*c,.1)
    assert float(r['common'])<=float(r['upper'])+1e-12
assert R['tree']['max_error']<.015
print('2 OK: 4 x 16384 noise patterns, optimal TV contraction at depth two, 101 error splits')
def pair_depth(m,f):
    # Backward recursion on distinct pairs, keeping all possible translations.
    live=set(itertools.combinations(range(m),2))
    for k in range(1,m+1):
        after={(i,j) for i,j in live if any(tuple(sorted(((f[i]+a)%m,(f[j]+a)%m))) in live for a in range(m))}
        if after==live:return m+1
        if not after:return k
        live=after
    return m+1
small=rows('robust_small')
for row in rows('loops'):
    m=int(row['m']);r=range(m)
    stats=Counter(); robust=Counter();rank=Counter()
    rules=itertools.product(r,repeat=m) if m<=6 else (tuple((j-i)%m for j,i in enumerate(p)) for p in itertools.permutations(r))
    for f in rules:
        if not all(sum((f[x]+a)%m==x for x in r)==1 for a in r):continue
        n=len(set(f))
        stats['consistent_all']+=1
        stats['bijective']+=n==m
        fixed=True
        for a in r:
            image=set(r)
            for _ in range(m-1):
                image={(f[x]+a)%m for x in image}
                if len(image)==1:break
            if len(image)!=1:
                fixed=False;break
        if not fixed:continue
        stats['convergent']+=1;stats['conv_nonconstant']+=n>1;stats['conv_bijective']+=n==m
        stats['conv_affine']+=any(all((v*x+f[0])%m==f[x] for x in r) for v in r)
        for t in range(pair_depth(m,f),5):
            robust[t]+=1;rank[t]=max(rank[t],n)
    for k in ['consistent_all','bijective','convergent','conv_nonconstant','conv_bijective','conv_affine']:
        assert int(row[k])==stats[k],(m,k)
    for item in small:
        if int(item['m'])==m:
            t=int(item['T'])
            assert (robust[t],rank[t])==(int(item['robust']),int(item['max_image']))
def pack(m,t):
    # All ordered divisors by minimizing the largest alphabet, padded by units.
    if t==1:return m
    return min(max(i,pack(m//i,t-1)) for i in range(1,m+1) if m%i==0)
import functools
pack=functools.lru_cache(None)(pack)
for row in rows('robust_constructions'):
    m=int(row['m']);t=int(row['T'])
    assert int(row['image'])==m//pack(m,t)
    sizes=list(map(int,row['parts'].split()))
    # Test the explicit digit shift on all possible live pairs via orbit representatives.
    tails=list(itertools.product(*[range(b) for b in sizes[1:]]))
    seq=[]
    for digits in tails:
        v=sum(d*math.prod(sizes[j+1:]) for j,d in enumerate(digits))
        seq.append(v)
    F=seq*sizes[0]
    assert len(set(F))==int(row['image'])
    diffs=set(range(1,m))
    for _ in range(t):
        diffs={(F[i]-F[(i-d)%m])%m for i in range(m) for d in diffs}-{0}
    assert not diffs
for m in [2,3,4,5]:
    # Directly pick the best subset at every accepted size for m <= 3,
    # and check attainability by greedy retention for larger alphabets.
    pairs=list(itertools.product(range(m),repeat=2))
    for k in range(1,len(pairs)+1):
        if m<=3:best=max(sum(i==j for i,j in s) for s in itertools.combinations(pairs,k))
        else:best=sum(x==y for x,y in sorted(pairs,key=lambda p:p[0]!=p[1])[:k])
        same(best/k,min(1,m/k))
print('3 OK: all maps m=2..6, consistency candidates m=7,8, 889 factor tests, selection')
for r in rows('clock'):
    for k in ['pure','dephased']:same(r[k],math.sin(int(r['t'])*math.pi/12)**2)
    same(r['blind'],.5)
for k,p in [('pure',1),('dephased',1/24)]:
    same(R['clock'][k]['joint_yes'],p)
    same(R['clock'][k]['stationary_error'],0)
for j,r in enumerate(rows('records')):same(r['records'],8-abs(j-8))
raw=list(csv.DictReader((P.parent/'data/moreva_centres.csv').open()))
photo=rows('moreva')
assert len(raw)==len(photo)==16
for v,r in zip(raw,photo):
    same(r['delta'],8*(int(v['x_pixel'])-39)/880)
    same(r['probability'],(834-int(v['y_pixel']))/(834-17))
    same(r['reference'],.25+.5*math.cos(float(r['delta'])/2)**2)
y=[float(r['probability']) for r in photo];d=[float(r['reference']) for r in photo]
same(R['plot_check']['constant_rmse'],(sum((v-sum(y)/16)**2 for v in y)/16)**.5)
same(R['plot_check']['curve_rmse'],(sum((v-w)**2 for v,w in zip(y,d))/16)**.5)
assert R['plot_check']['worst_curve_upper']<R['plot_check']['best_constant_lower']
print('4 OK: 24 conditional values, both projections, 17 tape positions, 16 markers')
for r,vec in zip(rows('agents'),[(1,Fr(1,6),Fr(1,6),Fr(2,7),Fr(5,36),Fr(5,42)),(1,1,1,1,0,0),
                               (Fr(1,7),Fr(1,7),Fr(1,294),Fr(1,7),Fr(1,7),Fr(1,7))]):
    for k,v in zip('diagonal off law_copy control shift_off shift_control'.split(),vec):same(r[k],v)
print('5 OK: all 18 performance rates vs analytical fractions')
a=rows('bridge')
assert len(a)==96
for row in a:
    selected=row['model']=='selection'
    forced_past=row['model']=='common_past' and int(row['forced'])
    n=4 if selected else 16
    assert int(row['total'])==16 and int(row['kept'])==n
    compatible=(int(row['x'])+int(row['a']))%4==0
    same(row['conditional'],1/16 if forced_past else int(compatible)/4)
print('6 OK: 96 joint probabilities in archive comparison')

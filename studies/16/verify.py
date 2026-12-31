"""Cross-check raw rules, calculated effects and path laws by different methods."""
import csv
import os
from collections import Counter
from fractions import Fraction as F
from itertools import product, permutations, combinations
from pathlib import Path
import certificate as cert
import classify as c
os.chdir(Path(__file__).resolve().parent)


def rows(name):
    with open('results/'+name+'.csv') as f:
        return list(csv.DictReader(f))


def rules():
    groups=c.distributions()
    assert len(groups)==512
    small=list(cert.small_words())
    for (r,shared),entries in groups.items():
        assert len(entries)==95
        rule=dict(zip(cert.PAIRS,[divmod(k,2) for k in c.table(r)]))
        short={tuple(map(int,p)):(n,L,S) for q,d,p,n,L,S in entries if q<=4}
        for d,words in small:
            key=tuple(sorted(Counter(words[0]).values()))
            n,L,S=short[key]
            live,sham=cert.law(rule,d,words,shared)
            assert all(i*sum(live)==j*n for i,j in zip(L,live))
            assert all(i*sum(sham)==j*n for i,j in zip(S,sham))
    G=rows('gates')
    assert len({(i['rule'],i['gate'],i['coupled']) for i in G})==len(G)==8192
    for row in G:
        r,g,s=map(int,[row['rule'],row['gate'],row['coupled']])
        rule=dict(zip(cert.PAIRS,[divmod(k,2) for k in c.table(r)]))
        name,b=cert.predicted(rule,s)
        v=c.bits(g)
        sign=v[1+b]-v[0] if name=='latch' and s and v[0]==v[3] else 0
        assert int(row['strong'])==sign
        if sign:
            assert list(map(F,row['curve'].split()))==[v[0]+sign*(F(1,4)-F(1,2**(d+1)))for d in range(1,10)]
    for s,target in [('1',64),('0',0)]:
        x=[i for i in G if i['coupled']==s]
        assert sum(i['strong']=='1' for i in x)==target
        assert sum(i['strong']=='-1' for i in x)==target
        assert sum(i['strict']=='1' for i in x)==(140 if s=='1' else 212)
        assert not any(int(i['strong']) for i in x if i['reversible']=='1')
    for s,qty in [('1',288),('0',32)]:
        selected=[i for i in rows('half_gates') if i['coupled']==s]
        assert Counter(i['sign'] for i in selected)=={'1':qty,'-1':qty}
        for entry in selected:
            v=list(map(int,entry['gate2']))
            r=int(entry['rule'])
            rule=dict(zip(cert.PAIRS,[divmod(k,2) for k in c.table(r)]))
            family,b=cert.predicted(rule,int(s))
            assert family=='latch'
            slope=v[1+b]-v[0]
            assert slope*int(entry['sign'])>0
            for q,d,p,n,L,S in groups[r,int(s)]:
                assert sum(a*b for a,b in zip(S,v))==n*v[0]
                assert F(sum(a*b for a,b in zip(L,v)),n)==v[0]+slope*(F(1,4)-F(1,2**(d+1)))
    print('Labelled 2-4 button replay, binary classification and half gates passed.')


def walk_boundary(A,B,z,per_wire=False):
    # Dirichlet equations at the hub (index zero) and each lamp separately.
    N=1+len(A)+len(B)
    mat=[[F(0)]*(N+1) for _ in range(N)]
    for i,m in enumerate(A+B,1):
        mat[0][0]+=m
        mat[0][i]-=m
        mat[i][0]-=m
        exit_weight=z*m if per_wire else z
        mat[i][i]+=m+exit_weight
        mat[i][-1]=exit_weight*(i<=len(A))
    for j in reversed(range(N)):
        z=mat[j][j]
        assert z
        mat[j]=[x/z for x in mat[j]]
        for k in range(j):
            if mat[k][j]:
                mat[k]=[x-mat[k][j]*y for x,y in zip(mat[k],mat[j])]
    return mat[0][-1]


def walks():
    for row in rows('walk'):
        a,b=[tuple(map(int,row[key].split()))for key in 'AB']
        assert walk_boundary(a,b,F(row['z']))==F(row['hitA'])
        assert walk_boundary(a,b,F(row['z']),True)==F(1,2)
    # Test the universal constant and its strict optimality at several rational values.
    for scale in [F(401,100),F(21,5),F(5),F(6),F(10)]:
        x=1+int(3*scale/(scale-4))
        for c0 in (4,scale):
            z=F(c0,2*x)
            assert ((F(x,x+z)+F(x,1+z))>F(2*x,2+z))==(c0==4)
    for row in rows('trials'):
        n=int(row['trials'])
        if row['test']=='walk':
            ref=next(x for x in rows('walk') if x['q']==row['q'] and x['z']==row['z'])
            assert abs(F(int(row['steps']),n)/F(ref['mean_steps'])-1)<F(1,50)
            exact=F(ref['hitA'])
        else:
            exact=F(13,24)
        assert abs(F(int(row['A']),n)-exact)<F(8,1000)
    print('Boundary equations, sharpness examples and trajectory checks passed.')


def noisy():
    # Physical supports, no difference graph, no state caching.
    for r in rows('channels'):
        if r['n']!='15': continue
        p=list(map(int,r['id'].split('-')))
        panels=[frozenset((i+x)%15 for x in p)for i in range(15)]
        counts=[sum(len(set().union(*subset))==3*k for subset in combinations(panels,k))for k in range(6)]
        while not counts[-1]:counts.pop()
        assert counts==list(map(int,r['counts'].split()))
        law=Counter()
        def visit(available,k,mass):
            if not available:
                law[k]+=mass
            for s in available:
                visit([t for t in available if t.isdisjoint(s)],k+1,mass/len(available))
        visit(panels,0,F(1))
        assert [law[k]for k in range(len(counts))]==list(map(F,r['law'].split()))
    h=rows('channel_pairs')
    assert len(h)==212
    assert sum(F(x['tap'])<F(1,2) and x['MA']!=x['MB'] for x in h)==13
    assert sum(F(x['tap'])<F(1,2) and int(x['MA'])>int(x['MB']) and (int(x['MA'])-int(x['MB']))%2==0 for x in h)==3
    print('Explicit disjoint sets and sequential histories for all 15-button panels passed.')


def controls():
    ref={row['test']:row for row in rows('interventions')}
    for name in ['aligned','same_tape_playback','fresh_bits_independent_OR','fresh_bits_independent_OR_sham','fresh_bits_independent_fair']:
        for side,offset in zip('AB',[(0,1),(0,0)]):
            vals=[]
            for coin,order,seed,second in product(range(2),permutations(range(2)),product(range(2),repeat=3),product(range(2),repeat=3)):
                if 'independent' not in name:second=seed
                word=[(coin+offset[k])%2 for k in order]
                other=word if name in ['same_tape_playback','fresh_bits_independent_OR_sham'] else [word[0]]*2
                v=seed[0] or any(seed[i+1]for i in word)
                h=second[0] or any(second[i+1]for i in other)
                vals.append(F(1+v-h,2) if name.endswith('fair') else F(v and not h))
            assert sum(vals)/len(vals)==F(ref[name]['p'+side])
    for row in rows('matched'):
        q=int(row['q'])
        for key in 'AB':
            offsets=[k for k,m in enumerate(map(int,row[key].split()))for _ in range(m)]
            assert len(offsets)==q
            for x in offsets:
                assert sorted((c+x)%q for c in range(q))==list(range(q))
            assert all(len({(c+x)%q for x in offsets})==int(row['d'+key]) for c in range(q))
    assert F(ref['remap_after']['forcedA'])==F(9,16)
    print('Explicit two-button interventions and context symmetries passed.')


if __name__=="__main__":
    if not __debug__:raise SystemExit('Run without -O')
    rules()
    controls()
    walks()
    noisy()

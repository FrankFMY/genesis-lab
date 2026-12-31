from decision import *
from pathlib import Path
import csv
E=(0,3,5,6)
def restore(sample):
    # A probe exposes three edges of the cube. One even endpoint per edge.
    return tuple(sum(bit(sample[a if a in sample else a^(1<<i)],i)<<i for i in R) for a in X)
def fixedpoint(w,f):
    matches=[y for y in X if w[f[y]]==y]
    assert len(matches)==1
    return matches[0]
def correct(observations):
    even=restore({a:observations[a] for a in E})
    if even==observations:return even
    # defect has to be in one of the two ends of the first edge with different components
    for a in E:
        for i in R:
            b=a^(1<<i)
            if bit(observations[a],i)!=bit(observations[b],i):return a
    raise AssertionError
def correct_with_read(w,u):
    a=correct(u)
    if type(a)==tuple:return a
    if w[a]==u[a]:
        for i in R:
            b=a^(1<<i)
            if bit(u[a],i)!=bit(u[b],i):a=b;break
        return restore({x:u[x] for x in E})
    return restore({x:(w[x] if x==a else u[x]) for x in E})
def alias(w):return all(bit(w[a],i)==bit(w[a^(1<<i)],i) for a in E for i in R)
def overview():
    stats=co.Counter()
    for w,n in census():
        stats['tables']+=1
        stats['profiles']+=len(n)
        stats['some_zero']+=int(min(n)==0)
        stats['some_multiple']+=int(max(n)>1)
        if min(n)==max(n)==1:
            stats['valid']+=1
            if fixed(w):stats['fixed']+=1
            elif serial(w):stats['dynamic_only']+=1
            else:stats['no_first']+=1
        else:stats['invalid']+=1
    stats['two_party_valid']=sum(all(sum(all(bit(a,i)==bit(f[i],bit(w[a],i)) for i in range(2)) for a in range(4))==1 for f in product(range(4),repeat=2)) for w in [tuple(bit(g[0],bit(a,1))+2*bit(g[1],bit(a,0)) for a in range(4)) for g in product(range(4),repeat=2)])
    for kind in ['id','class']:
        t=tree(kind)
        d,m,a=t(ALL)
        stats[kind+'_adaptive']=d
        stats[kind+'_tree_total']=m
        stats[kind+'_fixed_sets']=fixed_design(kind)[1]
        for j,w in enumerate(W):
            choices=ALL
            for z in range(d):
                if done(choices,kind):break
                a=t(choices)[2]
                choices&=parts[a][w[a]]
            assert done(choices,kind) and choices>>j&1
    with open('laws.csv','w',newline='') as f:
        out=csv.writer(f)
        out.writerow(['id','order','law','audit_class_mask','audit_any_mask'])
        for j,w in enumerate(W):
            assert bool(firsts(w))==serial(w)
            learned=restore({a:w[a] for a in E});assert learned==w
            other=N if serial(w) else C
            out.writerow([j,'fixed' if fixed(w) else 'dynamic' if serial(w) else 'no_first',''.join(map(str,w)),hitting(w,other)[1],hitting(w,W)[1]])
            for f in maps:
                y=fixedpoint(learned,f)
                assert [a for a in X if f[w[a]]==a]==[f[y]] and y==w[f[y]]
                stats['all_feedback_predictions']+=1
            for x in X:
                for v in range(1,8):
                    u=tuple(z^v if a==x else z for a,z in enumerate(w))
                    assert correct_with_read(w,u)==w
                    stats['corrected']+=1
                    if x not in E:
                        assert not alias(u) and restore({a:u[a] for a in E})==w and u!=w
                        stats['hidden_bad_rows']+=1
    return stats
if __name__=='__main__':
    data=overview()
    Path('overview.json').write_text(json.dumps(data,indent=2))
    print(data)

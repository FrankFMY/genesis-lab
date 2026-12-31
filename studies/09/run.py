"""Genesis 9.0. Simulated data except for a manual reading of one published plot."""
from pathlib import Path
import math, csv, json, itertools
import numpy as np
from math import comb
from fractions import Fraction as Fr
from collections import Counter
ROOT=Path(__file__).resolve().parent
OUT=ROOT/'results'
OUT.mkdir(exist_ok=True)
SEED=1850092601
def stream(k):
    return np.random.Generator(np.random.PCG64(np.random.SeedSequence([SEED,k])))
def write(name,items):
    items=list(items)
    with (OUT/name).open('w',newline='',encoding='utf-8') as f:
        writer=csv.DictWriter(f,fieldnames=items[0],lineterminator='\n')
        writer.writeheader()
        writer.writerows(items)
def words(m):
    return ((np.arange(1<<m)[:,None]>>np.arange(m))&1).astype('int32')
def ceiling(m,k):
    total=0; vol=0
    for r in range(m):
        vol+=comb(m,r)
        total+=max(0,2**m-k*vol)
    return 1-Fr(total,2**m*m)
def memory():
    m=12; k=16; rng=stream(1)
    w=words(m); s=2*w-1
    def score(code):
        a=s@(2*code-1).T
        return float((a.max(axis=1).mean()/m+1)/2),a.argmax(axis=1)
    triple=score(np.repeat(words(4),3,axis=1))[0]
    book=[];scores=[]
    for j in range(12):
        code=w[rng.choice(len(w),k,replace=False)].copy()
        for i in range(30):
            _,idx=score(code)
            vote=np.zeros_like(code)
            np.add.at(vote,idx,s)
            new=np.where(vote==0,code,(vote>0).astype('int32'))
            if np.array_equal(new,code):break
            code=new
        scorej,_=score(code)
        if not scores or scorej>max(scores):book=code.copy()
        scores.append(scorej)
    write('memory_book.csv',[{'state':j,'answer_word':''.join(map(str,c))} for j,c in enumerate(book)])
    write('memory_bounds.csv',[{'states':a,'max_success_bound':float(ceiling(m,a))} for a in range(1,2**m+1)])
    need=next(a for a in range(1,2**m+1) if ceiling(m,a)>=Fr(95,100))
    rng=stream(11); count=100000
    a=rng.integers(0,2,(count,m),dtype='int8')
    packed=(a*(1<<np.arange(m))).sum(axis=1)
    j=rng.integers(0,m,count);noise=(rng.random(count)<.02)
    inside=a[np.arange(count),j]^noise
    outside=((packed>>j)&1)^noise
    return dict(bound=float(ceiling(m,k)),exact_bound=str(ceiling(m,k)),triples=triple,
                search=scores,best=max(scores),required_at_95=need,full_recall_max=k/2**m,
                samples=count,buffer_accuracy=float((inside==a[np.arange(count),j]).mean()),
                paired_mismatch=int((inside!=outside).sum()))
def majority(r,e):
    z=(1-2*e)*r
    return (3*z-z**3)/2
def tree_values(c,depth):
    p=(.1-c)/(1-2*c); b=1-2*c
    ri=rb=rp=1.
    for d in range(depth+1):
        yield dict(level=d,shared=c,private=p,line=(1+.8**d)/2,independent=(1+ri)/2,
                   common=(1+b**d*rb)/2,upper=(1+b**d)/2,pilot=(1+rp)/2)
        ri,rb,rp=majority(ri,.1),majority(rb,p),majority(rp,2*p*(1-p))
def draw_tree(trials,depth):
    rng=stream(2)
    def flips(shape,p):return np.where(rng.random(shape)<p,-1,1).astype('int8')
    def vote(arr):
        for _ in range(depth):
            arr=np.sign(arr.reshape(len(arr),-1,3).sum(2))
        return arr[:,0]
    sums=np.zeros(4,dtype='int64')
    for start in range(0,trials,100):
        n=min(100,trials-start)
        root=flips((n,1),.5)
        i=root.copy(); s=root.copy(); t=np.ones_like(root)
        for _ in range(depth):
            i=i.repeat(3,axis=1);s=s.repeat(3,axis=1);t=t.repeat(3,axis=1)
            g=flips((n,1),.05)
            i*=flips(i.shape,.1);s*=g*flips(s.shape,1/18);t*=g*flips(t.shape,1/18)
        for a,pred in enumerate([i[:,0],vote(i),vote(s),vote(s*t)]):
            sums[a]+=(pred==root[:,0]).sum()
    return dict(zip(('line','independent','common','pilot'),map(int,sums)))
def tree():
    rows=list(tree_values(.05,60))
    write('tree.csv',rows)
    write('shared_sweep.csv',[list(tree_values(c/1000,30))[-1] for c in range(101)])
    n=30000;d=6;counts=draw_tree(n,d)
    return dict(depth=d,trials=n,correct=counts,expected=rows[d],level30=rows[30],
                max_error=max(abs(v/n-rows[d][k]) for k,v in counts.items()))
def loop():
    rows=[];examples=[]
    for m in range(2,9):
        r=range(m);n_bij=n_stable=n_both=n_nonconst=n_affine=0
        for perm in itertools.permutations(r):
            f=tuple((x-perm[x])%m for x in r)
            bij=len(set(f))==m
            n_bij+=bij
            stable=True
            for a in r:
                h=[(v+a)%m for v in f]
                # Basin of the guaranteed fixed point.
                seen={perm.index(a)}
                for _ in r:
                    new=seen.union(x for x in r if h[x] in seen)
                    if new==seen:break
                    seen=new
                if len(seen)!=m:
                    stable=False
                    break
            nonconst=len(set(f))>1
            affine=all((f[x]-f[0]-x*(f[1]-f[0]))%m==0 for x in r)
            n_stable+=stable;n_both+=stable and bij
            n_nonconst+=stable and nonconst;n_affine+=stable and affine
            if (stable and nonconst and sum(t['m']==m for t in examples)<3):
                examples.append(dict(m=m,map=' '.join(map(str,f)),affine=affine))
        rows.append(dict(m=m,total=m**m,consistent_all=math.factorial(m),bijective=n_bij,
                         convergent=n_stable,conv_nonconstant=n_nonconst,conv_affine=n_affine,
                         conv_bijective=n_both))
    write('loops.csv',rows);write('convergent_examples.csv',examples)
    write('selection.csv',[dict(kept=i/100,binary=min(1.,50/i),four_outcomes=min(1.,25/i)) for i in range(1,101)])
    return rows
def robust_depth(f):
    m=len(f); h={0}
    for t in range(1,m+1):
        g={d for d in range(m) if all((f[(x+d)%m]-f[x])%m in h for x in range(m))}
        if len(g)==m:return t
        if g==h:return None
        h=g
def factorizations(m,t,cap):
    if m==1:
        yield ();return
    if t:
        for b in range(2,min(m,cap)+1):
            if m%b==0:
                for rest in factorizations(m//b,t-1,b):
                    yield (b,)+rest
def witness(parts):
    m=math.prod(parts); f=[]
    for x in range(m):
        q=x; digits=[]
        for b in reversed(parts):
            q,d=divmod(q,b);digits.append(d)
        y=0
        for b,d in zip(parts,list(reversed(digits))[1:]+[0]):
            assert d<b
            y=y*b+d
        f.append(y)
    return tuple(f)
def robust():
    small=[]
    for m in range(2,9):
        counts=Counter();ranks=Counter()
        for perm in itertools.permutations(range(m)):
            f=tuple((x-p)%m for x,p in enumerate(perm))
            t=robust_depth(f)
            if t:
                counts[t]+=1
                ranks[t]=max(ranks[t],len(set(f)))
        for t in range(1,5):
            n=sum(counts[j] for j in range(1,t+1))
            rank=max(ranks[j] for j in range(1,t+1))
            best=min(factorizations(m,t,m))
            assert rank==m//best[0]
            small.append(dict(m=m,T=t,robust=n,max_image=rank))
    write('robust_small.csv',small)
    out=[]
    for m in range(2,129):
        for t in range(1,8):
            parts=min(factorizations(m,t,m));f=witness(parts)
            assert robust_depth(f)<=t and len(set(f))==m//parts[0]
            out.append(dict(m=m,T=t,parts=' '.join(map(str,parts)),image=len(set(f)),
                            retained_bits=math.log2(len(set(f)))))
    write('robust_constructions.csv',out)
    return dict(small=[v for v in small if v['T']==4],checks=len(out))
def clock():
    T=24
    phi=2*np.pi/T
    U=np.array([[np.cos(phi),-np.sin(phi)],[np.sin(phi),np.cos(phi)]])
    V=np.kron(np.roll(np.eye(T),1,axis=0),U)
    states=np.stack([np.linalg.matrix_power(U,t)[:,0] for t in range(T)])
    psi=states.flatten()/np.sqrt(T)
    pure=np.outer(psi,psi)
    mixed=pure*np.kron(np.eye(T),np.ones((2,2)))
    def compute(rho):
        arr=rho.reshape(T,2,T,2)
        marginal=np.trace(arr,axis1=0,axis2=2)
        cond=[T*arr[t,1,t,1] for t in range(T)]
        return dict(stationary_error=float(np.linalg.norm(V@rho@V.T-rho)),
                    reduced=marginal.tolist(),joint_yes=float(np.trace(pure@rho)),p=cond)
    a=compute(pure); b=compute(mixed)
    write('clock.csv',[dict(t=t,pure=a['p'][t],dephased=b['p'][t],blind=np.mean(a['p'])) for t in range(T)])
    error=max(abs(x-y) for x,y in zip(a.pop('p'),b.pop('p')))
    w=words(8); tape=np.zeros_like(w); seq=[]
    for t in range(17):
        counts=Counter(map(tuple,tape.tolist()))
        h=sum(n/256*math.log2(256/n) for n in counts.values())
        seq.append(dict(t=t,records=h,states=len(counts),paired=16-t))
        if t<16:
            j=t if t<8 else 15-t
            tape[:,j]^=w[:,j]
    write('records.csv',seq)
    assert not tape.any()
    return dict(pure=a,dephased=b,max_conditional_difference=error)
def plot_check():
    with (ROOT/'data/moreva_centres.csv').open() as f:
        rows=list(csv.DictReader(f))
    x=np.array([(int(r['x_pixel'])-39)/110 for r in rows])
    y=np.array([(834-int(r['y_pixel']))/817 for r in rows])
    curve=.5+.25*np.cos(x)
    rmse=lambda v:float(np.linalg.norm(v)/np.sqrt(len(v)))
    const=rmse(y-y.mean()); model=rmse(y-curve)
    write('moreva.csv',[dict(delta=u,probability=v,reference=r) for u,v,r in zip(x,y,curve)])
    return dict(n=len(x),min=float(min(y)),max=float(max(y)),mean=float(np.mean(y)),
                constant_rmse=const,curve_rmse=model,
                worst_curve_upper=model+.015+.25*.03,
                best_constant_lower=const-.015)
def agents():
    q=7
    laws=np.array(list(itertools.product(range(q),range(1,q),range(q))))
    cases=np.array(list(itertools.product(range(q),range(q))))
    def law(theta,x,a):
        u,v,w=theta.T
        return (u[:,None]*x+v[:,None]*a+w[:,None])%q
    x,a=cases.T
    z=law(laws,x,a)
    n=len(laws)
    rows=[]
    for kind,idx in [('passive',[0,q+1,2*q+2]),('active',[0,q+1,q]),('shuffled',[])]:
        # Enumerate the learner's posterior under a uniform law prior.
        data=z[:,idx]
        feasible=np.all(data[:,None]==data[None,:],axis=2)
        i,j=np.where(feasible)
        assert np.all(feasible.sum(1)==feasible.sum(1)[0])
        train=off=hit=changed=control=control_new=0
        for s in range(0,len(i),512):
            ii=i[s:s+512];jj=j[s:s+512]
            zz=z[ii];guess=z[jj]
            train+=np.sum(zz[:,x==a]==guess[:,x==a])
            hit+=np.sum(np.all(zz==guess,axis=1))
            off+=np.sum(zz[:,x!=a]==guess[:,x!=a])
            changed+=np.sum(((zz[:,x!=a]+1)%q)==guess[:,x!=a])
            # a in the grid now indexes a target. Unique action that would meet it.
            U,V,W=laws[jj].T
            inv=np.array([pow(int(v),-1,q) for v in V])
            act=((a-U[:,None]*x-W[:,None])*inv[:,None])%q
            obs=law(laws[ii],x,act)
            control+=np.sum(obs==a)
            control_new+=np.sum((obs+1)%q==a)
        pairs=len(i)
        rows.append(dict(mode=kind,candidates=int(feasible[0].sum()),pairs=pairs,diagonal=float(train/(pairs*q)),
                         off=float(off/(pairs*q*(q-1))),law_copy=float(hit/pairs),
                         control=float(control/(pairs*q*q)),shift_off=float(changed/(pairs*q*(q-1))),
                         shift_control=float(control_new/(pairs*q*q))))
    write('agents.csv',rows)
    # One unit per copy, 1 or 2 worlds. The teaching phase offers no trade-off.
    # In the conflict, one faithful or two slightly different worlds are available.
    def utility(i,options):
        return max(options,key=lambda o:o[i])
    free=[(1,1.),(2,2.)];conflict=[(1,1.),(2,0.)]
    return dict(learners=rows,objectives=[dict(goal=g,practice=utility(j,free)[0],conflict=utility(j,conflict)[0])
                                          for j,g in enumerate(['count','exact_count'])])
if __name__=='__main__':
    data={'seed':SEED}
    for f in (memory,tree,loop,robust,clock,plot_check,agents):
        data[f.__name__]=f()
        print(f.__name__,'ok')
    (OUT/'summary.json').write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')

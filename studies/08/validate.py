"""Cross-checks using a separate angular decomposition, local operations and raw laws."""
import csv,math,numpy as np, itertools as it,json,collections as co
from pathlib import Path
from scipy.special import lpmv
from scipy.spatial.transform import Rotation
def read(name):
    with open(name,newline='') as f:return list(csv.DictReader(f))
def sky():
    # Q is the restriction of a homogeneous harmonic quartic.
    # Integrate on a different circle and evaluate the m=1..4 modes at each declination.
    data=read("auger100.csv")
    ra=np.radians([float(x['ra_deg']) for x in data])
    sd=np.sin(np.radians([float(x['dec_deg']) for x in data]))
    seeds=np.random.SeedSequence(json.load(open("seeds.json"))["challenge"]).spawn(9)
    R=Rotation.from_quat(np.random.default_rng(seeds[0]).normal(size=(4096,4))).as_matrix()
    z=.37;rho=np.sqrt(1-z*z)
    phi=2*np.pi*np.arange(32)/32
    u=np.array([rho*np.cos(phi),rho*np.sin(phi),np.full(32,z)]).T
    P=((u@R)**4).sum(axis=-1)-.6
    m=np.arange(1,5)
    zf=np.fft.rfft(P,axis=1)[:,1:5]/16
    A=lpmv(m[:,None],4,sd)/lpmv(m,4,z)[:,None]
    coeff=np.concatenate([zf.real,-zf.imag],axis=1)
    var=np.tile((A**2).sum(axis=1)/2,2)
    B=(coeff/np.sqrt((coeff**2)@var)[:,None]).T
    def prediction(x):
        cs=[]
        for trig in (np.cos,np.sin):
            for j in range(4):cs.append(trig(x*(j+1))@A[j])
        return np.stack(cs,axis=-1)@B
    obs=prediction(ra)
    golden=json.load(open('sky.json'))['main'];i=abs(obs).argmax()
    assert abs(obs[i]-golden['signed'])<1e-10 and i==golden['idx']
    a=np.random.default_rng(seeds[1])
    counts=naive=0
    for start in range(0,65535,1024):
        T=abs(prediction(a.uniform(0,2*np.pi,(min(1024,65535-start),100))))
        counts+=int((T.max(axis=1)>=abs(obs[i])).sum());naive+=int((T[:,i]>=abs(obs[i])).sum())
    assert (counts,naive)==(golden["k"],golden["single_k"])
    print("Sky independently via real harmonics, 65535 controls:",counts,naive)
def partial():
    # Generate the 744 tables again with a different criterion: all 64
    # profiles of one-bit local operations must have one solution.
    ops=np.array(list(it.product(range(4),repeat=3)))
    f=np.array([sum(((ops[:,i]>>((x>>i)&1))&1)<<i for i in range(3)) for x in range(8)]).T
    raw=read("processes.csv");G={}
    for mask in range(4096):
        w=np.array([sum(((mask>>(4*i+(x%(1<<i))+((x>>(i+1))<<i)))&1)<<i for i in range(3)) for x in range(8)])
        if not np.all(np.sum(w[f]==np.arange(8),axis=1)==1):continue
        obs=[]
        for free in (2,1,0):
            for a in range(8):
                if a>>free&1:continue
                answer=w[a+((w[a]>>free&1)<<free)]
                obs.append(answer&~(1<<free))
        label=int(all(len(set((w>>i)&1))>1 for i in range(3)))
        G[''.join(map(str,w))]=(label,''.join(map(str,obs)))
    assert len(G)==len(raw)==744
    for row in raw:assert G[row['law']]==(int(row['no_first']),row['answers'])
    # Reconstruct the four clipped decision trees from their run logs.
    prices=read('policies.csv')
    for scenario,g in it.groupby(read('choices.csv'),key=lambda x:(int(x['balanced']),int(x['allowed']))):
        tree={};loss=tot=0
        for r in g:
            j=int(r['id']);w=raw[j];history=()
            values=[int(c) for c in w['answers']]
            for h in (2,1,0):
                for val in range(8):
                    if not(val>>h&1):values.append(int(w['law'][val])>>h&1)
            path=list(map(int,r['path'].split()))
            assert sum(i>=12 for i in path)<=scenario[1]
            for i in path:
                assert tree.setdefault(history,i)==i
                history+=((i,values[i]),)
            out=int(r['answer']);assert tree.setdefault(history,-1-out)==-1-out
            y=int(w['no_first']);mult=(8,85)[y] if scenario[0] else 1
            q=sum(1 if i<12 else 4 for i in path)+(10 if out==2 else 100*(out!=y))
            loss+=q*mult;tot+=mult
        target=next(a for a in prices if (int(a['balanced']),int(a['allowed']))==scenario)
        assert abs(float(target['loss'])-loss/tot)<1e-10
    print("All 4096 tables, 64 profiles per table, 2976 decision paths OK")
def symmetry():
    s=read('symmetry.csv');records=read("certificates.csv")
    assert set(r['word'] for r in records)==set(Path("remaining.txt").read_text().split()) and len(records)==208
    for r in records:
        g=list(map(int,r['law'].split()));w=r['word'];x=int(r['start'])
        assert len(g)==32 and not g[0] and max(g)<32 and min(g)>=0
        assert all((u^v)&~(g[u]^g[v]) for u in range(32) for v in range(u))
        for c in w:
            i=ord(c)-65
            x=(x&~(1<<i))|(g[x]&(1<<i))
        assert x==int(r['end']) and x
        assert len(set(zip(w,reversed(w))))==len(set(w))==5
    # Count canonical halves by length, number of labels introduced and last label.
    D={(1,0):1}
    totals=co.Counter()
    for t in range(2,16):
        d=co.Counter()
        for (k,a),n in D.items():
            for j in range(min(k+1,5)):
                if j!=a:d[max(k,j+1),j]+=n
        D=d
        if t not in (14,15):continue
        for p in it.permutations(range(5)):
            if any(p[p[i]]!=i for i in range(5)):continue
            for (k,a),n in D.items():
                centres=[x for x in range(5) if x!=a and x==p[x]] if t==14 else [-1] if a!=p[a] else []
                for z in centres:
                    if set(range(k))|set(p[:k])|({z} if z>=0 else set())==set(range(5)):
                        totals[t+15,sum(j!=p[j] for j in range(5))//2]+=n
    assert totals=={(int(r['length']),int(r['swaps'])):int(r['all5']) for r in s}
    assert sum(totals.values())==282882610
    assert sum(int(x['unresolved']) for x in s)==208
    print('Symmetry enumeration counts and 208 direct witnesses OK')
def origin():
    from fractions import Fraction as R
    for row in read('bellman.csv'):
        if int(row['d'])==0 and row['price']=='1/100':assert R(row['best'])==R(129,700)
        assert R(row['best'])==min(R(row[key]) for key in ['read','wrong','abstain'])
    r=read('forest.csv')
    for n,nt,ng,mixed in [(3,744,216,192),(4,5541744,1594224,1450432)]:
        sub=[x for x in r if int(x['n'])==n]
        assert sum(int(x['classes']) for x in sub)==ng
        assert sum(int(x['laws']) for x in sub)==nt
        assert sum(int(x['laws']) for x in sub if 0<int(x['without_first'])<int(x['variants']))==mixed
    print("Bellman minima and forest totals OK")
if __name__=="__main__":
    sky();partial();symmetry();origin()

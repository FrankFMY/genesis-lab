"""Exploratory directional test. Fixed declinations, randomized right ascensions."""
import numpy as np, math,json,itertools,csv
from scipy.spatial.transform import Rotation
from scipy.stats import beta
from pathlib import Path
from math import factorial
G=json.loads(Path('seeds.json').read_text())
streams=np.random.SeedSequence(G['challenge']).spawn(9)
def rng(i): return np.random.default_rng(streams[i])
def rotations(n,r):
    q=r.normal(size=(n,4))
    return Rotation.from_quat(q).as_matrix()
def read():
    with open('auger100.csv',newline='') as f:raw=list(csv.DictReader(f))
    assert [int(r["rank"]) for r in raw]==list(range(1,101))
    assert len(set(r["id"] for r in raw))==100
    a,d,e=[np.array([float(row[k]) for row in raw]) for k in ('ra_deg','dec_deg','E_EeV')]
    assert np.all((0<=a)&(a<360)) and np.all(abs(d)<=90) and e.min()==78 and e.max()==166
    return np.deg2rad(a),np.deg2rad(d)
def vec(a,d):
    return np.stack((np.cos(a)*np.cos(d),np.sin(a)*np.cos(d),np.broadcast_to(np.sin(d),a.shape)),axis=-1)
def q(u,R):
    z=u@R
    return np.sum((z*z)**2,axis=-1)-.6
powers=[(i,j,4-i-j) for i in range(5) for j in range(5-i)]
def mon(u):
    x,y,z=np.moveaxis(u,-1,0);v=[]
    for b in (x,y,z):
        b2=b*b;v.append([1,b,b2,b*b2,b2*b2])
    return np.stack([v[0][i]*v[1][j]*v[2][k] for i,j,k in powers],axis=-1)
class Filter:
    def __init__(self,d,rot):
        self.d=d;self.rot=rot
        self.w=mon(rot.transpose(0,2,1)).sum(axis=1).T
        self.w*=np.array([24//math.prod(factorial(i) for i in ijk) for ijk in powers])[:,None]
        # Q+0.6 has Fourier frequencies up to four; its square up to eight.
        # 16 equally spaced angles integrate both moments exactly.
        a=np.arange(16)[:,None]*2*np.pi/16
        b=mon(vec(np.broadcast_to(a,(16,len(d))),d))
        self.mu=b.mean(axis=0).sum(axis=0)
        z=(b-b.mean(axis=0)).reshape(-1,15)
        cov=z.T@z/16
        self.sd=np.sqrt(np.sum((cov@self.w)*self.w,axis=0))
        assert np.min(self.sd)>.1
        self.kernel=self.w/self.sd
    def score(self,a):
        x=mon(vec(a,self.d)).sum(axis=-2)
        return (x-self.mu)@self.kernel
    def direct(self,a,ids):
        out=[]
        for i in ids:
            R=self.rot[i]
            means=q(vec(np.broadcast_to((np.arange(19)*2*np.pi/19)[:,None],(19,len(self.d))),self.d),R)
            out.append((q(vec(a,self.d),R).sum(axis=-1)-means.mean(axis=0).sum())/np.sqrt(means.var(axis=0).sum()))
        return np.stack(out,axis=-1)
def ci(k,n):
    return [0 if not k else float(beta.ppf(.025,k,n-k+1)),1 if k==n else float(beta.ppf(.975,k+1,n-k))]
def run(f,obs,n,r,perm=False):
    s=f.score(obs);best=int(abs(s).argmax());T=float(abs(s[best]))
    ids=np.array([0,2,29,1001,best])
    assert np.max(abs(f.direct(obs,ids)-s[ids]))<1e-10
    mx=[];single=[]
    for start in range(0,n,512):
        shape=(min(n-start,512),len(obs))
        a=r.permuted(np.broadcast_to(obs,shape),axis=1) if perm else r.uniform(0,2*np.pi,size=shape)
        score=f.score(a)
        if start==0:assert np.max(abs(f.direct(a[:24],ids)-score[:24,ids]))<1e-10
        mx.append(abs(score).max(axis=1));single.append(abs(score[:,best]))
    mx=np.concatenate(mx);single=np.concatenate(single)
    K=int(np.sum(mx>=T));b=int(np.sum(single>=T))
    return dict(n=n,idx=best,signed=float(s[best]),single_k=b,naive_p=(b+1)/(n+1),k=K,p=(K+1)/(n+1),mc95=ci(K,n),
        threshold95=float(np.quantile(mx,.95,method='higher')),axis_columns=f.rot[best].tolist(),
        raw_mean=float(q(vec(obs,f.d),f.rot[best]).mean()),null_mean=float((f.mu@f.w[:,best]-.6*len(obs))/len(obs)),
        false_local5=float((mx>=np.quantile(single,.95)).mean())),mx,single
def alternatives(d,k,n,r):
    # Independent random true orientation for every sky, shared across its events.
    R=rotations(n,r)
    a=np.empty((n,len(d)));row,col=np.indices(a.shape);row=row.ravel();col=col.ravel()
    while len(row):
        proposal=r.uniform(0,2*np.pi,size=len(row))
        u=vec(proposal,d[col])
        z=np.einsum("ni,nij->nj",u,R[row])
        density=1+k*(np.sum(z**4,axis=1)-.6)
        assert np.all(density>=-1e-12)
        good=r.random(len(row))*(1+.4*k)<=density
        a[row[good],col[good]]=proposal[good]
        row,col=row[~good],col[~good]
    return a
def main():
    a,d=read()
    f=Filter(d,rotations(4096,rng(0)))
    z,mx,single=run(f,a,65535,rng(1))
    alt=run(f,a,16383,rng(2),True)[0]
    f2=Filter(d,rotations(4096,rng(3)))
    second=run(f2,a,16383,rng(4))[0]
    print(z,alt['p'],second['p'],flush=True)
    power=[]
    for j,k in enumerate([0,1,2.5,3.5]):
        sims=alternatives(d,k,4096,rng(5+j))
        ts=np.concatenate([abs(f.score(t)).max(axis=1) for t in np.array_split(sims,8)])
        vals=(len(mx)-np.searchsorted(np.sort(mx),ts,side="left")+1)/(len(mx)+1)
        n=int(np.sum(vals<=.05))
        power.append(dict(kappa=k,reject=n,total=len(ts),fraction=n/len(ts),ci=ci(n,len(ts))))
    print(power)
    edges=np.linspace(0,8,161)
    with open('sky_hist.csv','w',newline='') as fp:
        w=csv.writer(fp);w.writerow(['left','right','axis_count','search_count'])
        w.writerows(zip(np.round(edges[:-1],3),np.round(edges[1:],3),np.histogram(single,edges)[0],np.histogram(mx,edges)[0]))
    Path('sky.json').write_text(json.dumps(dict(main=z,permuted=alt,rotations2=second,power=power),indent=2)+'\n')
if __name__=="__main__":main()

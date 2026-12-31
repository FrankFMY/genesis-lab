"""Finite-horizon survival of a visible pattern, by propagation of probability mass."""
from forks import *
from scipy.sparse import csr_matrix
F=make(5476,22901)
targets={'A':3+60*64,'B':27+36*64}
def options(x):
    return [z for z in range(64) if (F[(x&63)+64*z]&63)==x&63]
def curve(home,constant,K,nb):
    # A missing state in the matrix is absorption after K consecutive missed observations.
    S=home&63;start=home if constant<0 else S
    pairs=[(start,0)];ids={pairs[0]:0};ii=[];jj=[];dd=[]
    for j,(x,counter) in enumerate(pairs):
        for fault in [0]+[1<<i for i in range(nb)]:
            p=x^fault
            y=int(F[p]) if constant<0 else int(F[(p&63)+64*constant])&63
            t=0 if y&63==S else counter+1
            if t==K:continue
            u=(y,t)
            if u not in ids:ids[u]=len(pairs);pairs.append(u)
            ii.append(ids[u]);jj.append(j);dd.append(int(fault==0))
    n=len(pairs)
    def mat(vals):return csr_matrix((vals,(ii,jj)),shape=(n,n),dtype=float)
    no=mat(dd);yes=mat(1-np.array(dd))
    probs=np.array([.01,.05,.1,.25]);mass=np.zeros((n,len(probs)));mass[0]=1
    out=[]
    for t in range(1,257):
        mass=(no@mass)*(1-probs)+(yes@mass)*(probs/nb)
        if t in [1,2,4,8,16,32,64,128,256]:
            out.extend((t,k,round(float(z),14)) for k,z in zip([1,5,10,25],mass.sum(axis=0)))
    return out
def main():
    data=[]
    for mode,x in targets.items():
        for nb,K in product((6,12),(2,4,8,16)):
            tables=[]
            for constant in [-1]+options(x):
                a=curve(x,constant,K,nb)
                tables.append({(t,k):v for t,k,v in a})
            for t,k in tables[0]:
                v=[u[t,k] for u in tables];i=v.index(max(v[1:]),1)
                data.append(dict(home=mode,exposed=nb,deadline=K,ticks=t,pct=k,natural=v[0],baseline=v[1+options(x).index(x>>6)],best=v[i],bestZ=options(x)[i-1]))
    write('survival.csv',data)
    for r in data:
        if r['deadline']==4 and r['ticks']==256:print(r['home'],r['exposed'],r['pct'],*[round(r[k],6) for k in ['natural','baseline','best']])
if __name__=='__main__':main()

"""Exploratory test for unknown IID setting probabilities. CP and a fixed horizon, not optional stopping."""
from pathlib import Path
import random,json,csv
import numpy as np
from scipy.stats import binom,beta
from game import causal,target
def lower(k,n=120,alpha=.001):
    return float(beta.ppf(alpha/6,k,n-k+1)) if k else 0.
def cutoff(p,n=120,level=.0005):
    return next((k for k in range(n+1) if binom.sf(k-1,n,p)<=level),n+1)
def main():
    n=120
    cuts=np.array([cutoff(1-lower(k)) for k in range(41)])
    print([(j,round(lower(j),5),cuts[j]) for j in [0,5,10,15,20,25,30,35,40]])
    rng=np.random.default_rng(int(Path('robustseed').read_text()))
    out=[]
    for label,dist in [('uniform',[1/3]*3),('raw',[3/7,1/7,3/7]),('rare',[.475,.05,.475])]:
        z=rng.multinomial(n,dist,size=100000)
        low=z.min(axis=1)
        for name,score in [('ordinary',n-z[:,1]),('target',np.full(len(z),n)),('noisy',rng.binomial(n,.975**3,size=len(z))),('leaked',np.full(len(z),n))]:
            out.append((label,name,len(z),int((score>=96).sum()),int((score>=cuts[low]).sum())))
    with open('robust.csv','w',newline='') as f:
        wr=csv.writer(f);wr.writerow(['source','mechanism','batches','naive_reject','robust_reject']);wr.writerows(out)
    print(out)
    v=list(csv.DictReader(open('game_trials.csv')))
    least=min(sum(r['setting']==s for r in v) for s in ('001','010','100'))
    print('original game',least,cuts[least])
    Path('robust.json').write_text(json.dumps({'min_count':least,'cuts':cuts.tolist()}))
if __name__=='__main__':main()

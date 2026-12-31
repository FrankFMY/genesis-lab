"""Estimate the per-episode contrast with a fair choice on the original checking schedule."""
from common import read,save,dec
from statistics import mean,stdev
from math import sqrt
from itertools import product
def contrasts():
    rows=[{k:int(v)for k,v in r.items()} for r in read('contrast_starts')]
    assert len(rows)==4096
    people={(int(r['id']),int(r['weak'])):r for r in read('consensus_starts')}
    original=read('consensus')
    for weak,fake,accept in product(range(2),repeat=3):
        part=[r for r in rows if (r['weak'],r['synthetic'],r['accept'])==(weak,fake,accept)]
        assert sorted(r['id']for r in part)==list(range(512))
        for r in part:
            h=people[r['id'],weak]
            assert r['n']==3*4096 and r['W']==sum(int(h['w'+str(k)])for k in range(3))
            if not accept:assert r['realized']==int(h['shadow'if fake else 'right'])
        match=[r for r in original if r['mode']=='main'and int(r['weak'])==weak]
        assert sum(r['checks']for r in part)==sum(int(r['checks'])for r in match)
        def rate(key):return mean(r[key]/(2*r['n'])for r in part)
        u,v,w=map(rate,('chosen2','W2','E2'))
        diff=[(2*r['chosen2']-r['W2']-r['E2'])/(4*r['n'])for r in part]
        delta=mean(diff)
        assert abs(delta-u+(v+w)/2)<1e-12
        err=1.96*stdev(diff)/sqrt(len(part))
        yield dict(weak=weak,synthetic=fake,accept=accept,n=sum(r['n']for r in part),
                   checks=sum(r['checks']for r in part),selected=dec(u),fair=dec((v+w)/2),
                   forceW=dec(v),forceE=dec(w),gain=dec(delta),lo=dec(delta-err),
                   hi=dec(delta+err),positive=sum(x>0 for x in diff))
if __name__=='__main__':save('contrast',contrasts())

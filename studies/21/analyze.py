"""Proportions by complete world or start. Descriptive 95% Monte Carlo intervals."""
from common import read,save,dec
from itertools import groupby
from statistics import mean,stdev
from math import sqrt

def groups(file):
    for name,g in groupby(read(file),key=lambda r:r['mode']):
        a=list(g)
        assert [int(r['id']) for r in a]==list(range(512))
        yield name,a

def band(a):
    s=1.96*stdev(a)/sqrt(len(a));m=mean(a)
    return list(map(dec,(m,m-s,m+s)))

def effects():
    for m,rs in groups('starts'):
        def shares(k,n):return [int(r[k])/n for r in rs]
        count=lambda r:[int(r['p'+str(j)]) for j in (0,1,3,4)]
        p,lo,hi=band([sum(count(r))/4096 for r in rs])
        yield dict(mode=m,mean=p,low=lo,high=hi,all_four=sum(min(count(r))>512 for r in rs),
                   shut=dec(mean(shares('p2',1024))),now=dec(mean(shares('now',8192))),
                   later=dec(mean(shares('later',32768))),closed_later=dec(mean(shares('shut_later',8192))))

def lifted():
    for file in ('transfer','spread','objects'):
        names=dict(transfer=('hits','present','future',192),spread=('picks','now','later',3),
                   objects=('pick','now','hit12',3))
        req,today,tomorrow,n=names[file]
        for m,rs in groups(file):
            def values(k,den):return [int(a[k])/den for a in rs]
            p,lo,hi=band(values(req,n))
            acc,al,ah=band(values(tomorrow,12*12096 if file=='objects'else n))
            calibrated=file!='objects'
            yield dict(study=file,mode=m,conditional=dec(mean(float(a['p' if file=='spread' else 'p_reference'])for a in rs)) if calibrated else '',
                first=sum(int(a['first']) for a in rs)if calibrated else '',pick=p,low=lo,high=hi,
                now=dec(mean(values(today,n))),later=acc,late_low=al,late_high=ah)

def contrasts():
    g=dict(groups('objects'))
    for a,b in [('raw','fair'),('raw','flat'),('raw','random_rows'),('raw','unwritten'),
                ('remote','unseen'),('natural','natural_fair'),('natural_c','natural_cfair'),
                ('natural_c','natural'),('natural_cfair','natural_fair')]:
        changes=[(int(u['hit12'])-int(v['hit12']))/(12*12096)for u,v in zip(g[a],g[b],strict=True)]
        m,l,h=band(changes)
        yield dict(test=a,reference=b,difference=m,low=l,high=h,above=sum(x>0 for x in changes))

if __name__=='__main__':
    save('effects',effects());save('outcomes',lifted());save('paired_effects',contrasts())

"""Descriptive statistics over starts. Never treat correlated trials as independent."""
from common import read,dec,save
from itertools import groupby
from statistics import mean,stdev
from math import sqrt

def groups(name):
    for k,g in groupby(read(name),key=lambda r:r['mode']):yield k,list(g)

def total(g,k):return sum(int(r[k])for r in g)

def summary(study):
    for m,rs in groups(study):
        rows=[r for r in rs if study!='timing' or r['block']!='2']
        for side in ['0','1']:
            g=[r for r in rows if r['side']==side]
            n=total(g,'n');q=total(g,'asks_P')
            out=dict(study=study,mode=m,side=side,n=n)
            for k in ('P','N','R','hits'):out[k]=dec(total(g,k)/n)
            out['ask']=q
            for k in ('right_P','off_P','off_hits'):
                d=n if k=='off_hits' else q
                out[k]=dec(total(g,k)/d) if d and k in g[0] else ''
            yield out

def interval(xs):
    n=len(xs);x=mean(xs);d=1.96*stdev(xs)/sqrt(n)
    return dict(n=n,mean=dec(x),lo=dec(x-d),hi=dec(x+d))

def intervals(study):
    g=dict(groups('starts'if study=='timing'else study+'_starts'))
    n=3*(1024 if study=='timing'else 512)
    for m,rs in g.items():
        delta=lambda r:sum(int(r[t])for t in ('p0','p1','p2'))
        tests=dict(early=[(int(r['late'])+delta(r))/n for r in rs],
                   late=[int(r['late'])/n for r in rs],contrast=[delta(r)/n for r in rs],
                   accuracy=[int(r['hits'])/n for r in rs])
        if study!='timing':
            tests.update(disable_gap=[(int(r['hits'])-int(r['off_hits']))/n for r in rs],
                         fair_gap=[(int(r['hits'])-int(f['hits']))/n for r,f in zip(rs,g['fair'],strict=True)])
        for metric,xs in tests.items():
            pos=sum(all(int(r[t])>0 for t in ('p0','p1','p2'))for r in rs) if metric=='contrast' else ''
            yield dict(study=study,mode=m,metric=metric,**interval(xs),positive_all=pos)

def transfer():
    for m,rs in groups('transfer'):
        for k in ('optimal','gain','accuracy'):
            def frac(r):
                n=int(r['n'])
                if k=='optimal':return int(r['optimal6'])/(6*n)
                if k=='gain':return int(r['gain6'])/int(r['best6'])
                return .25+.75*(int(r['base6'])+int(r['gain6']))/(6*n*56)
            yield dict(mode=m,metric=k,**interval([frac(r)for r in rs]))

def allrows(f):
    for study in ('timing','rehearsal','echo'):yield from f(study)

if __name__=='__main__':
    save('summary',allrows(summary))
    save('intervals',allrows(intervals))
    save('transfer_summary',transfer())

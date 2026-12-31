"""Aggregate evaluation windows and use the start, not a time step, as replicate."""
from common import read,save,dec
from statistics import mean,stdev
from math import sqrt
from collections import defaultdict,Counter

names=['first','pairs','option','match','active','consensus']

def aggregate():
    for name in names:
        groups=defaultdict(Counter)
        single=name in names[:2]
        for r in read(name):
            if name=='first' and r['block']=='2':continue
            u={k:int(v)for k,v in r.items()if k!='mode'}
            if single:u['E']=u['n']-u['W']
            if name=='first':u['harm']=u['changes']-u['fixes']
            cases=['all']
            if not single:cases.append(r.get('weak',r.get('conflict')))
            for case in cases:groups[r['mode'],case].update(u)
        for (m,case),r in groups.items():
            n=r['n']
            def pair(k):
                w=3 if name=='consensus' else 1
                return dec((w*r[k]+r['other'])/((w+int(not single))*n))
            row=dict(study=name,mode=m,case=case,n=n)
            for k in ['W','E','N','prior','right','other']:
                row[k]=dec(r[k]/n) if k not in ('N','other') or not single else ''
            row.update(joint=pair('right'),fixes=r['fixes'],harm=r['harm'])
            for k in 'WEN':
                row['test_'+k]=dec(r['test_'+k]/r[k])if name=='active' and r[k]else ''
            row['alternate']=pair('reverse')if name=='active'else ''
            yield row

def intervals():
    def result(study,mode,key,num):
        values=list(num)
        assert len(values)==512
        x=mean(values)
        d=1.96*stdev(values)/sqrt(len(values))
        return dict(study=study,mode=mode,metric=key,mean=dec(x),lo=dec(x-d),hi=dec(x+d),
                    above_zero=sum(v>0 for v in values))
    def data(name):
        return [dict((k,int(v))for k,v in t.items()if k!='mode')for t in read(name+'_starts')if t.get('mode','main')==('minus_plus' if name=='active' else 'main')]
    for name in names[:2]:
        rows=data(name)
        cols=['w0','w1','w3'if name=='first'else 'w2']
        for k,f in [('W',lambda r:sum(r[j]for j in cols)/3072),
                    ('every_block',lambda r:int(min(r[j]for j in cols)>512)),
                    ('old_gain',lambda r:(r['right']-r['prior'])/3072)]:
            yield result(name,'main',k,(f(r)for r in rows))
    for name in names[2:]:
        a={(r['id'],r.get('conflict',r.get('weak'))):r for r in data(name)}
        m='minus_plus' if name=='active' else 'main'
        if name=='consensus':
            for r in a.values():
                r['n']=12288
                r['W']=r['w0']+r['w1']+r['w2']
        for key in ['W','old_gain']+(['vs_uniform','vs_synthetic'] if name=='consensus'else []):
            def func(r):
                return (r['W'] if key=='W'else r['right']-r[dict(old_gain='prior',vs_uniform='uniform',vs_synthetic='shadow')[key]])/r['n']
            for side in [0,1]:
                yield result(name,m,key+str(side),(func(a[i,side])for i in range(512)))
            yield result(name,m,key+'_gap',(func(a[i,1])-func(a[i,0])for i in range(512)))
        if name!='consensus':
            yield result(name,m,'checking_gap',(a[i,0]['N']/a[i,0]['n']-a[i,1]['N']/a[i,1]['n']for i in range(512)))
        if name=='active':
            for k in 'WEN':
                yield result(name,m,'test_'+k,(r['test_'+k]/r[k]for (i,d),r in a.items()if d))

if __name__=='__main__':
    save('summary',aggregate())
    save('intervals',intervals())

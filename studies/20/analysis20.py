"""Summarize by independent start. Confidence ranges are descriptive normal Monte Carlo intervals."""
from common import F,read,save
from itertools import groupby
from statistics import mean,stdev
from math import sqrt

def dec(v):return '%.10f'%float(v)
def avg(v):return dec(mean(v))
def band(a):
    x=mean(a);se=stdev(a)/sqrt(len(a))
    return dict(mean=dec(x),low=dec(x-1.96*se),high=dec(x+1.96*se))
def series():
    for m,rs in groupby(read('late'),lambda r:r['mode']):
        group=list(rs)
        assert len(group)==3
        if m in ('KR','KS','KF'):
            by_id=[[int(x['picked'])for x in life]for _,life in groupby(read('lives_'+m),lambda r:r['id'])]
        else:
            by_id=[[int(r['pick'+str(k)])for k in range(3)] for r in read('controls') if r['mode']==m]
        assert len(by_id)==512
        assert list(map(sum,zip(*by_id)))==[int(r['chosen_first']) for r in group]
        n=sum(int(r['n'])for r in group)
        assert n==512*6144
        yield dict(mode=m,starts=len(by_id),**band([sum(x)/6144 for x in by_id]),
                   all_three=sum(min(x)>1024 for x in by_id),min_picks=min(map(min,by_id)),
                   base=dec(sum(int(x['base_hits'])for x in group)/n),
                   hint=dec(sum(int(x['hint_hits'])for x in group)/n))

def recover():
    for name in ['repair','internal']:
        for m,g in groupby(read(name),lambda r:r['mode']):
            rows=list(g)
            for block in range(5 if name=='repair' else 3):
                rs=[x for x in rows if int(x['block'])==block]
                assert len(rs)==512
                vals=lambda field:[int(r[field])/int(r['n']) for r in rs]
                yield dict(mode=m,block=block,port=avg(vals('port')),**band(vals('route')),
                           base=avg(vals('base_hits')),hint=avg(vals('hint_hits')),
                           above=sum(v>(.25 if m=='free' else .5) for v in vals('route')))

def rates(counts):
    a,b,c,d=counts
    n=a+b+c+d
    def mu(x,y):return F(y-x,x+y) if x+y else F(0)
    u=mu(a,b);v=mu(c,d)
    balanced=1+((u-v)/2)**2
    linked=1+F((a+b)*(c+d),2*n*n)*(u-v)**2 if n else F(1)
    if n:
        # Direct probability of equality under linked replay versus a shuffled replay.
        hit=sum(F(s*s+t*t,(s+t)*n)for s,t in [(a,b),(c,d)] if s+t)
        miss=F(2*(a+c)*(b+d),n*n)
        assert hit+miss==linked
    return balanced,linked

def witness():
    for mode in ('echo','linked','equal','reverse'):
        plays=read('cells_'+mode)
        for rule in ([mode] if mode in ('echo','linked')else ['echo','linked']):
            index=int(rule=='linked')
            within=[];contrast=[];noise=[];gap=[];false=[];opp=[]
            for i,rs in groupby(plays,lambda r:r['id']):
                # The hidden colour and witness coding are available only for evaluation.
                rates_at={}
                for r in rs:
                    key=int(r['colour'])^(int(i)%2), int(r['private'])^int(r['flip'])
                    cells=[int(r['n'+k])for k in ['00','01','10','11']]
                    assert sum(cells)==min(64,int(r['visits']))
                    rates_at[key]=rates(cells)[index]
                assert len(rates_at)==8
                def compare(a,ua,b,ub):
                    x,y=rates_at[a,ua],rates_at[b,ub]
                    return x/(x+y)
                # Compare clones differing in the second private bit.
                within.append(float(mean(compare(0,u,0,u^1)for u in [1,2])))
                noise.append(float(mean(compare(1,u,1,u^1)for u in [1,2])))
                contrast.append(float(mean(compare(0,u,1,v)for u in (1,2)for v in (1,2))))
                gap.append(float(mean(compare(0,u,1,v)-compare(0,u^1,1,v)
                                     for u in (1,2)for v in (1,2))))
                false.append(float(mean(compare(0,u^1,1,v)for u in (1,2)for v in (1,2))))
                opp.append(min(compare(0,u,0,u^1)for u in (1,2))>F(1,2))
            assert len(within)==512
            yield dict(exposure=mode,rule=rule,**band(within),both_strict=sum(opp),
                       placebo=avg(noise),conflict_noise=avg(contrast),
                       agree_noise=avg(false),private_shift=avg(gap))

def ordinary():
    for m,g in groupby(read('witness_choices'),lambda x:x['mode']):
        rs=list(g)
        fun=lambda key:sum(int(r[key])for r in rs)
        assert len(rs)==512 and fun('conflict_total')+fun('agree_total')==2097152
        diff=[int(r['conflict_picks'])/int(r['conflict_total'])-
              int(r['agree_picks'])/int(r['agree_total'])for r in rs]
        yield dict(mode=m,conflict=dec(fun('conflict_picks')/fun('conflict_total')),
                   agree=dec(fun('agree_picks')/fun('agree_total')),**band(diff))
if __name__=='__main__':
    save('summary',series());save('recovery_summary',recover())
    save('private',witness());save('ordinary',ordinary())

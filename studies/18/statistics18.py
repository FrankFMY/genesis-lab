"""Descriptive rates and a binomial interval obtained by directly inverting tails."""
from math import exp,log1p,sqrt
from common import F,read,save

def cdf(k,n,p):
    # Used only at small counts and small p.
    b=exp(n*log1p(-p));ans=b
    for i in range(k):
        b*=((n-i)/(i+1))*p/(1-p)
        ans+=b
    return ans

def bound(k,n,target):
    lo=0.0;hi=100/n
    for _ in range(75):
        c=(lo+hi)/2
        if cdf(k,n,c)>target:lo=c
        else:hi=c
    return (lo+hi)/2

def calculate():
    row=read('direct')[0];n=int(row['n']);k=int(row['passed'])
    cond=next(x for x in read('conditional') if x['mode']=='own'and x['episodes']=='512')
    pre=F(int(cond['complete']),104976*int(cond['n']))
    p=F(k,n)
    lo=bound(k-1,n,.975) if k else 0
    hi=bound(k,n,.025)
    per=lambda v:'%.8f'%(float(v)*1e8)
    return dict(observed=p,conditional_prediction=pre,predicted_count='%.8f'%float(n*pre),
                observed_per_100m=per(p),lower_per_100m=per(lo),upper_per_100m=per(hi))
if __name__=='__main__':save('interval',[calculate()])

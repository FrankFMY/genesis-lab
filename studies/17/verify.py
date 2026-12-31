"""Internal checks that connect the different representations and recorded data."""
from common import F, M, T, read, save
from math import sqrt,comb
from itertools import product
from collections import Counter
import os
from pathlib import Path
os.chdir(Path(__file__).resolve().parent)


def check_curves():
    data={(x['mechanism'],int(x['trial'])):float(x['p_self']) for x in read('free')}
    assert len(data)==5*65
    for row in read('free_exact'):
        t=int(row['prior_visits'])
        s=F(row['p_self'])
        assert s==(F(row['p_A']) if t<T else 1-F(row['p_A']))
        assert abs(float(s)-data[row['mechanism'],t+1])<6e-13
    for row in read('blind_free'):
        assert abs(float(F(row['exact']))-float(row['match']))<6e-13
    for mode in ('fresh','frozen_mean_0','frozen_mean_1'):
        assert data[mode,1]==.5 and data[mode,32]>.5>data[mode,33] and data[mode,65]>.5
    assert data['fresh',36]<.5<data['fresh',37]
    assert all(data['frozen_mean_0',i]==data['frozen_mean_1',i] for i in range(1,66))
    for f in ('balanced','trained','recovered'):
        for inv in (0,1):
            v=[F(r[f]) for r in read('frozen')if int(r['inverted'])==inv]
            assert Counter((k>F(1,2))-(k<F(1,2)) for k in v)=={1:6,0:6,-1:4}
    return data


def check_stationarity():
    # Verify a rational measure, constructing moves independently of the solver.
    def code(x):
        order=list(dict.fromkeys(x))
        return ''.join(str(order.index(k))for k in x)
    rows=read('stationary_states')
    dist={(x['state_A'],x['state_B']):F(x['weight']) for x in rows}
    assert len(dist)==120 and sum(dist.values())==1 and min(dist.values())>0
    moved=Counter()
    r=0
    for (a,b),mass in dist.items():
        Wa,Wb=[sum(t.count(x)for x in t)for t in (a,b)]
        p=F(64+Wa-Wb,128)
        r+=mass*p
        for symbol in '01':
            moved[code(a[1:]+symbol),b]+=mass*p/2
        for symbol in '0123':
            moved[a,code(b[1:]+symbol)]+=mass*(1-p)/4
    assert dict(moved)==dist
    assert r==F(read('stationary')[3]['exact'])
    for row in read('stationary')[1:]+read('blind_bounds'):
        assert F(row['upper'])>F(row['lower'])>F(1,2)
    print('Stationarity on 120 equality patterns verified.')


def check_tables():
    # Exhaustive Boolean emission tables against an exact conditional law.
    h=read('neutral_tables')
    active=[int(x['table'])for x in h if x['neutral']=='1' and F(x['perfect_gain'])>0]
    assert active==[6,9]
    for row in read('repair'):
        p,q=F(row['p0']),F(row['p1'])
        assert F(row['paired'])==F(1,2)+F(3,64)*(p-q)**2
    for row in read('conflict'):
        e,f=F(row['live_error']),F(row['private_flip'])
        assert F(row['p_live'])==F(1,2)+F(3,32)*(f-e)*(1-e-f)
    # Verify all 8 nonlinear grid corners at m=4 without suffix sums.
    for row in read('thresholds'):
        i,j=int(row['i']),int(row['j'])
        total=0
        for table in product((-1,1),repeat=4):
            k=(table[0]+table[3]+2)//2
            l=table.count(1)
            for x,y in product(range(5),repeat=2):
                count=comb(4,x)*comb(4,y)*k**x*(2-k)**(4-x)*l**y*(4-l)**(4-y)
                sign=lambda a,t:int(a>=t)-int(a<=-t)
                total+=count*(sign(2*x-4,i)+sign(2*y-4,i))*sign(x-y,j)
        assert F(row['p_self'])==F(1,2)+F(total,4*16*2**4*4**4)
    for row in read('nonlinear'):
        assert int(row['negative'])==0 and F(row['min_p'])>=F(1,2)
    for r in read('switch'):
        m,k=int(r['m']),int(r['new_per_tag'])
        assert F(r['p_old_tag'])==F(1,2)+F((m-1)*(m-2*k),32*m*m)
    print('Controls, nonlinear thresholds and passive neutrality verified.')


def compare(data,write):
    blind={int(x['trial']):float(F(x['exact'])) for x in read('blind_free')}
    out=[]
    grouping={}
    for x in read('trials')+read('blind_trials'):
        t=int(x['trial'])
        mode=x.get('mode',x.get('condition'))
        p=.5
        if mode in ('self','inverted'):
            p=data['fresh',t]
        if mode=='external':p=1-data['fresh',t]
        if mode=='opposed':p=data['opposed',t]
        if mode=='frozen':p=data['frozen_mean_0',t]
        if mode=='erase':p=data['fresh',t] if t<=32 else (data['fresh',t-32] if t<65 else 1-data['fresh',33])
        if mode=='four_slots':p=blind[t]
        n=int(x['runs'])
        k=int(x.get('self_choices',x.get('matching')))
        z=(k-n*p)/sqrt(n*p*(1-p))
        ones=int(x.get('ones',x.get('emitted_ones')))
        assert abs(ones/n-.5)<5/sqrt(4*n)
        if 'tag_zero' in x:assert abs(int(x['tag_zero'])/n-.5)<5/sqrt(4*n)
        if 'causal_switches'in x: assert int(x['causal_switches'])==(0 if mode=='override'else k)
        assert abs(z)<5,(mode,t,z)
        grouping.setdefault(mode,[]).append(abs(z))
        if t in (1,32,33,37,65):
            out.append(dict(mode=mode,trial=str(t),sample=str(n),hits=str(k),observed=f'{k/n:.8f}',
                            predicted=f'{p:.10f}',z=f'{z:.4f}'))
    assert len(grouping)==12 and all(len(v)==65 for v in grouping.values())
    paired=read('paired')
    assert len(paired)==24 and sum(int(r['disagreements']) for r in paired)==0
    assert abs(int(paired[-1]['matched'])/int(paired[-1]['runs'])-data['fresh',24])<.0025
    if write:save('crosscheck',out)
    else:assert out==read('crosscheck')
    print('780 marginal comparisons. Largest absolute simulation discrepancy in SE units:',
          round(max(max(v)for v in grouping.values()),3))


def main(write=False):
    if not __debug__:raise SystemExit('Run without -O')
    check_stationarity()
    check_tables()
    compare(check_curves(),write)


if __name__=='__main__':main()

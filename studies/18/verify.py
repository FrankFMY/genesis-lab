"""Cross-check archived outputs and replay individual circuits with physical input bits."""
from common import F,read,step
from math import sqrt
from collections import Counter
from itertools import product
from audit_lives import replay
from statistics18 import calculate

def check_circuit(row):
    g,w,a,b=(int(row[k])for k in ('address','write','motor','route'))
    worlds=[(0,0),(0,1),(1,0)]+([(1,1)]if row['assay']=='independent' else [])
    for (h,pol),x,z in product(worlds,range(2),range(2)):
        for d in (0,1):
            q=step(g,w,0,x,d,pol,h)
            act=a//3**q%3
            if row['assay']=='faithful'and (pol^(h*d))!=d:
                assert act==2 and (b>>q)&1==0
            else:
                assert act==1-d and step(g,w,q,z,d,pol,h)==q
                j=step(g,w,q,z,act,pol,h)
                assert a//3**j%3==2 and (b>>j)&1==h
    assert a%3!=2

def census():
    totals={}
    for assay,file,field in [('independent','partition','all_prefixes'),('faithful','faithful','history')]:
        h=read(file)
        assert sum(int(x['encoders'])for x in h)==4096
        totals[assay]=[sum(int(x['encoders'])*int(x[k])for x in h)for k in ['free',field]]
    for x in read('enumeration'):
        assert totals[x['assay']]==[int(x['free']),int(x['history'])]
    successes=read('circuits')
    assert len({tuple(row.values())for row in successes})==len(successes)==1280
    assert Counter(row['assay']for row in successes)=={'independent':512,'faithful':768}
    for r in successes:check_circuit(r)
    for r in read('orders'):
        assert F(r['joint'])==F(r['local'])*F(int(r['pass_all']),362880)
    print('Independent counting methods agree. Replayed all 1,280 passing circuits.')

def population():
    laws={}
    for r in read('population'):
        key=(r['model'],int(r['t']))
        laws[key]={k:F(int(r[k]),int(r['den']))for k in ['parked','solved_parked','identified']}
        if r['model']=='relative'and key[1]>=2:
            assert list(laws[key].values())==[F(17,27),F(2,27),F(2,9)]
    errors=[]
    for r in read('simulation'):
        n=int(r['n']); key=(r['model'],int(r['t']))
        assert n==1000000
        if key in laws:
            probs=laws[key].copy()
            probs.update(connected=probs['parked']/2,solved_connected=probs['solved_parked']/2)
            for k,v in probs.items():
                a=int(r[k])
                if v in [0,1]:assert a==n*v
                else:errors.append(abs(a-n*float(v))/sqrt(n*float(v*(1-v))))
        if r['model']=='clock'and key[1]>=2:assert int(r['solved_connected'])==n
    assert len(laws)==66 and len(read('simulation'))==165
    assert max(errors)<5
    print('Simulation versus exact propagation. Maximum absolute marginal SE discrepancy',round(max(errors),4))

def paths():
    for r in read('transfer'):
        n=int(r['colours'])
        assert F(r['early_all'])=={'clock':1-F(1,2*n),'ignore_colour':F(n-1,2*n),'reference':0}[r['policy']]
    for r in read('worlds'):
        n=int(r['colours'])
        assert int(r['minimum_states'])==dict(independent=5**n+2,faithful=3**n+2,shared=2*3**n+1)[r['model']]
    for r in read('budget'):
        a=F(r['alpha'])
        assert F(r['excess'])==(1-6*a)/16
    for r in read('twins'):
        assert F(r['future_control'])==(F(1,2)if int(r['cut'])else 1-int(r['remap']))
    print('History bounds, route cuts, transfer and adaptive budget checked.')

def development():
    histories=read('development')
    assert len(histories)==33
    for ticks in [3,8,16]:
        series=[r for r in histories if int(r['ticks'])==ticks]
        for k in ('stable','free','history','first_frozen'):
            l=[int(r[k])for r in series]
            assert l==sorted(l)
        assert int(series[-1]['stable'])==1000000 and int(series[-1]['history'])==0
    assert sum(int(r['free'])for r in histories if r['episodes']=='512')==3170
    for r in read('conditional'):
        assert int(r['n'])==sum(int(r[k])for k in ('complete','unreachable','pending'))
    direct=read('direct')[0];audit=read('shadow')
    passed=replay()
    assert [{k:str(v)for k,v in r.items()} for r in passed]==read('replay')
    assert {(int(r['life']),int(r['episode']))for r in audit if r['kind']=='pass'}=={(r['life'],r['episodes'])for r in passed}
    waiting=[r for r in audit if r['kind']=='limit']
    assert len(waiting)==int(direct['pending'])
    for r in waiting:
        assert int(r['missing'])&~int(r['reachable']) and not int(r['can_finish'])
    assert {k:str(v)for k,v in calculate().items()}==read('interval')[0]
    print('Checked direct and shadow histories, plus interval. Full passes',len(passed),'at limit',len(waiting))

if __name__=='__main__':
    if not __debug__:raise SystemExit('Run without -O')
    census();population();paths();development()

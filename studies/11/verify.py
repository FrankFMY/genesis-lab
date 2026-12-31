"""Small independent checks. Run after unpacking or after regeneration."""
from selected import *
from robust import controls
from collections import Counter
import hashlib
def data(n):return json.loads((OUT/n).read_text())
def nums(n):return [{k:int(v) for k,v in r.items()} for r in rows(n)]
def total(a,k):return sum(r[k] for r in a)
def basic():
    a=nums('scan.csv');assert len(a)==8192
    m=[r for r in a if r['task']==0 and r['r']==r['l']==2]
    assert [total(m,k) for k in ['cold1','warm1','warm2','warm4','warmever']]==[1208,876,76,0,0]
    assert [(r['rule'],r['r'],r['l'],r['warmever']) for r in a if r['warmever'] and not r['task']]==[(70,2,3,105),(199,2,3,105)]
    for f in [70,199]:
        F,resp,allowed,good=solve(f=f)
        assert len(good)==340
        W=Counter(evolve(i,32,f) for i in range(4096))
        assert sum(W[x] for x in good)==105
        assert sum(evolve(x,32,f) in good for x in range(4096) if x not in good)==51
        for x in good:
            for a,b in product([0,1],repeat=2):
                z=evolve(paint(x,a,b),8,f)
                for k in sum(loop(z,lambda u:F[u]),[]):assert resp[k]==(a,b)
    ser=nums('serial_nonzero.csv')
    for spatial,expected in [(True,[372,214,2,0]),(False,[128,180,0,0])]:
        z=[r for r in ser if (r['port']==0)==spatial]
        assert [total(z,k) for k in ('cold','warm','cold_forever','warm_forever')]==expected
    for name in ['feedback','raw']:
        a=nums(name+'_nonzero.csv')
        b=[r for r in a if r['task']==1 and r['warm_repeat']]
        assert not any(r['cold_repeat'] for r in a if r['task']==2)
        if name=='feedback':
            assert all(r['toggle']==1 for r in b) and Counter(r['rule'] for r in b)=={105:12,150:12,201:4,108:4}
        else:
            assert Counter(r['rule'] for r in b)=={105:68,150:68} and sum(r['tau']>=r['l'] for r in b)==84
    # Exhaustive independent check of a raw adaptive schedule. One pair for all warm
    # starts and all waits reachable on a finite orbit. Verify closure of the ready set.
    f=150;R={evolve(x,32,f) for x in range(4096)}
    assert len(R)==16
    for x in R:
        for a,b in product([0,1],repeat=2):
            z=evolve(put(evolve(put(x,0,a),2,f),6,b),8,f)
            assert z in R
            for y in sum(loop(z,lambda u:step(u,f)),[]):
                for q in (0,1):assert (evolve(put(y,0,q),2,f)>>2&1)==a^b^q
    print('A–D checked')
def localcheck():
    def bit(f,a,b,c):return f>>((a<<2)|(b<<1)|c)&1
    # Rebuild the 32 cases in truth table order.
    A=[]
    for f in range(256):
        for g in range(256):
            for i in range(32):
                u,v,x,y,q=[i>>j&1 for j in range(5)]
                if bit(f,q,bit(f,x,u,v),bit(g,u,v,y))!=x^y^q:break
            else:A.append((f,g))
    assert A==[(105,150),(150,150)]
    for name in ['free0','free1']:
        assert total(nums_subset(name+'.csv',['strict']),'strict')==0
    assert [len(rows(f'free{i}.csv')) for i in [0,1]]==[1542,1474]
    for i in [0,1]:
        a=data(f'big{i}.json');b=data(f'cycles{i}.json')
        assert len(a['successes'])==len(b)==[14,21][i]
        assert len(set(r['trial'] for r in a['successes']))==[12,17][i]
        for r,c in zip(a['successes'],b):check_witness(r,c)
    for r in rows('witness.csv'):check_witness(r)
    print('E–F checked')
def nums_subset(n,keys):return [{k:int(r[k]) for k in keys} for r in rows(n)]
def check_witness(r,verify=None):
    f=words(r['rules']);pre,cyc=loop(int(r['initial']),lambda x:strans(f,x))
    assert int(r['first'])==cyc[0] and int(r['transient'])==len(pre)
    if verify:assert pre==verify['tail'] and cyc==verify['cycle']
    v=counts(cyc);assert v['strict']
    for k in v.keys()&r.keys():assert v[k]==int(r[k])
def main():
    basic();localcheck()
    for i in (0,1):
        a=rows(f'born{i}.csv');assert len(a)==[277,294][i]
        assert len({(r['batch'],r['trial']) for r in a})==[218,227][i]
        for r in a:openworld(r)
        a=nums(f'rich{i}.csv')
        assert len(a)==[18359,18485][i]
        assert sum(r['future']>r['future_best'] and r['now']>r['now_best'] for r in a)==1
        assert sum(r['period']-r['future']>r['future_best'] and r['period']-r['now']>r['now_best'] for r in a)==[1,3][i]
    for name,r in selected().items():
        H,F,C=openworld(r);v=controls(C)
        assert v['now']>v['now2'] and v['future']>v['later2']
        assert v['now']<v['now3'] and v['future']<v['later3']
        a=[r for r in rows('all_scores.csv') if r['case']==name]
        for mode in ('natural','fixed'):assert sum(int(r[mode]) for r in a)==1<<24
        assert sum(int(r['natural'])*int(r['both']) for r in a)==dict(G=6392796,H0=13546352,H1=15540224)[name]
        print(name,v['now'],v['now2'],v['future'],v['later2'])
    print('G–H, witnesses and totals checked')
if __name__=='__main__':main()

"""Internal consistency across tables, mechanisms, paired interventions and start-level summaries."""
from common import read,DATA,HERE
import analyze as a
import short
from itertools import permutations,product
from collections import Counter
if not __debug__:raise SystemExit('Run without -O')

def check(name,rows):
    assert read(name)==[{k:str(v)for k,v in r.items()} for r in rows],name
def group(study):
    first=study=='timing'
    starts=dict(a.groups('starts'if first else study+'_starts'))
    g=dict(a.groups(study))
    assert len(g)==(15 if first else 10) and g.keys()==starts.keys()
    bins=read('transients' if first else study+'_bins')
    blocks=4 if first else 3
    t=2048 if first else 1024
    assert len(bins)==blocks*2*t.bit_length()
    history=read('history'if first else study+'_history')
    assert len(history)==blocks*2*t
    for m,rs in g.items():
        byid=starts[m]
        assert [int(r['id']) for r in byid]==list(range(512))
        assert len(rs)==blocks*2
        for i,r in enumerate(rs):
            assert (int(r['block']),int(r['side']))==divmod(i,2)
            assert int(r['n'])==512*t//2==sum(int(r[x])for x in 'PNR')
            if m=='main':
                u=[x for x in bins if (x['block'],x['side'])==(r['block'],r['side'])]
                assert [int(x['end'])for x in u]==[1<<i for i in range(t.bit_length())]
                assert a.total(u,'n')==t*512
                for k in r:
                    if k not in ('mode','seed'):assert r[k]==u[-1][k]
        indices=[0,2,6]if first else[0,2,4]
        for j,i in enumerate(indices):
            assert a.total(byid,'p'+str(j))==int(rs[i]['P'])-int(rs[i+1]['P'])
        assert a.total(byid,'hits')==sum(int(rs[i]['hits'])for i in indices)
        assert a.total(byid,'late')==sum(int(rs[i+1]['P'])for i in indices)
        if first:
            assert a.total(byid,'closed')==a.total(rs[4:6],'P')
            assert a.total(byid,'late_hits')==sum(int(rs[i+1]['hits'])for i in indices)
        else:
            for k,v in [('off_hits','off_hits'),('ask','asks_P'),('right','right_P'),('off','off_P')]:
                assert a.total(byid,k)==sum(int(rs[i][v])for i in indices)
    cmp='denied' if first else 'twist'
    for m,n in zip(starts['main'],starts[cmp],strict=True):
        assert all(m[k]==n[k]for k in ('p0','p1','p2','late'))
        assert all(int(m[k])>0 for k in ('p0','p1','p2'))
    if first:
        assert read('coupled')==[dict(mode='denied',same_decisions='8388608',same_records='8388608')]
    else:
        for i,r in enumerate(g['main']):
            if i%2:assert r['right_P']==r['asks_P'] and r['hits']==r['off_hits']
            else:assert r['off_P']==g['fair'][i]['off_P']==g['missing'][i]['right_P']
def joint():
    grids=dict(a.groups('grid'))
    assert len(grids)==5
    for m,rs in a.groups('transfer'):
        assert len(rs)==512 and len(grids[m])==54
        assert [int(r['id']) for r in rs]==list(range(512))
        for k in ('n','optimal6','gain6','best6','base6','P6','N6','R6'):
            assert a.total(rs,k)==a.total(grids[m],k)
        for i,r in enumerate(grids[m]):
            j,h=divmod(i,9)
            assert [int(r[k])for k in ['demand','h','n']]==[j,h,512]
            w=list(permutations((4,2,1)))[j]
            gains=[w[0]*h,w[1]*8,w[2]*8]
            weights=[int(r[k+'6'])for k in 'PNR']
            assert sum(weights)==6*512
            assert int(r['gain6'])==sum(x*y for x,y in zip(gains,weights))
            assert int(r['base6'])==w[0]*(8-h)*6*512
            assert int(r['best6'])==max(gains)*6*512
            assert int(r['optimal6'])==sum(w for g,w in zip(gains,weights)if g==max(gains))
            if m=='exact':assert int(r['optimal6'])==6*512
    samples=Counter()
    for r in read('practice'):samples[tuple(r[k]for k in ('mode','h','role','topic'))]+=int(r['n'])
    assert len(samples)==162 and all(n==(128 if k[0]=='exact'else 64)for k,n in samples.items())
    challenge={r['mode']:r for r in read('challenges')}
    assert len(challenge)==12 and int(challenge['destroy']['gain6'])<0
    assert all(int(challenge[k]['optimal6'])==0 for k in ['destroy','stale_demand','stale_weather'])
    assert len(read('direction'))==132
    for r in read('direction'):
        assert sum(int(r[k+'6'])for k in 'PNR')==6*512
        assert 0<=int(r['success168'])<=6*int(r['oracle28'])
def durable():
    held=read('held_out')
    assert len(held)==144 and all(r['hits']==r['n']==r['disabled4']=='3968' and r['min_margin']=='16' for r in held)
    t={(r.get('method','raw'),r['batch'],int(r['flips']),int(r['generation'])):r
       for r in read('duration')+read('repairs')}
    assert len(t)==(16+54)*62
    final=read('endpoints')
    assert len(final)==8192
    for kind,e in product(['balanced','shuffled'],[0,1,2,4,8,16,24,32]):
        rs=[x for x in final if x['batch']==kind and int(x['flips'])==e]
        assert len(rs)==512
        r=t['raw',kind,e,62]
        assert a.total(rs,'hits')==int(r['hits']) and sum(int(x['hits'])==64 for x in rs)==int(r['perfect'])
    for (m,b,e,j),r in t.items():
        assert int(r['n'])==32768 and 0<=int(r['hits'])<=32768
        if b=='balanced' and ((m=='raw' and e<=1)or(m=='bijective' and e<=15)):
            assert int(r['perfect'])==512
    assert t['raw','shuffled',0,10]['constant']=='512'
    assert t['center','shuffled',0,62]['hits']=='32503'

if __name__=='__main__':
    assert len(set((HERE/'seeds.txt').read_text().split()))==32
    for name in ['timing','rehearsal','echo']:group(name)
    joint();durable()
    check('short',short.check())
    check('summary',a.allrows(a.summary));check('intervals',a.allrows(a.intervals))
    check('transfer_summary',a.transfer())
    print('Genesis 22 | cross-table totals, matched controls, thresholds, accuracy and start intervals passed.')

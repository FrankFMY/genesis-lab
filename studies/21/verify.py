"""Verify the released tables without running the four simulations."""
from common import read,DATA,HERE,F
from itertools import groupby
import theory as t
import analyze as a
from collections import Counter

def check(name,rows):
    calc=[{k:str(v)for k,v in r.items()} for r in rows]
    assert calc==read(name),name

def first():
    starts=dict(a.groups('starts'))
    bins=read('bins')
    blocks=read('blocks')
    assert len(starts)==18 and len(blocks)==90 and len(bins)==1080
    assert len(read('life'))==10240
    for m,rs in starts.items():
        total=Counter()
        for b in range(5):
            tag='p'+str(b)
            g=[r for r in bins if (r['mode'],int(r['block']))==(m,b)]
            assert [int(r['end'])for r in g]==[2**k for k in range(12)]
            assert sum(int(r['n'])for r in g)==512*2048
            end=next(r for r in blocks if r['mode']==m and int(r['block'])==b)
            for k in ['n','picked','now','later','proposals']:assert end[k]==g[-1][k]
            assert sum(int(r[tag]) for r in rs)==int(end['picked'])
            for k in ('now','later'):total[('shut_' if b==2 else '')+k]+=int(end[k])
        for k in total:assert sum(int(r[k])for r in rs)==total[k]
    for x,y in zip(starts['main'],starts['denied'],strict=True):
        assert [x['p'+k]for k in '01234']==[y['p'+k]for k in '01234']
    assert read('paired')==[dict(epochs='5242880',identical_actions_and_writes='5242880')]
    s={r['mode']:float(r['share'])for r in read('stationary')if r['depth']=='32'}
    for r in read('effects'):
        if r['mode'] in s:assert abs(float(r['mean'])-s[r['mode']])<.0015
    assert read('effects')[0]['all_four']=='512'

def chains():
    g=dict(a.groups('transfer'))
    assert len(g)==11
    for m,p in dict(balanced=.4,changed=.4,stale=.3,broken=.3,closed=1/3,reverse=4/13,uniform=1/3).items():
        assert all(abs(float(r['p_reference'])-p)<1e-10 for r in g[m])
    for i,rs in groupby(read('maps'),key=lambda r:int(r['id'])):
        q=list(rs)
        assert len(q)==12
        for r in q:assert sorted(r['permutation'])==list('0123')
        for k in range(4):assert sorted(r['input']for r in q[3*k:3*k+3])==list('012')
        assert all(q[j]['input']!=q[j+3]['input'] for j in range(6,9))
    assert len(read('maps'))==6144
    for r in read('edges'):
        if r['mode'] in ('balanced','changed'):
            assert sorted(int(r['n'+k])for k in '0123') in ([0,0,0,16],[4]*4)
    assert len(read('edges'))==432

def waves():
    waves=read('waves')
    links=read('glimpses')
    g=dict(a.groups('spread'))
    assert len(waves)==1536 and len(links)==512 and len(g)==21
    for i in range(512):
        v=links[i];flat=0
        for h in range(3):
            r=waves[3*i+h]
            j=int(v['cue_topic'][h])
            s=int(v['ab'][int(v['bc'][int(v['cd'][j])])])
            assert (i,h,j,s)==tuple(int(r[k])for k in ['id','cue','topic','source'])
            obs=[int(r['h'+k])for k in '0123'];flat+=min(obs)==1
            assert sum(obs)==4
            for z in range(3):
                x=[int(r['a'+str(4*z+k)])for k in range(4)]
                assert sorted(x)==(sorted(4096*(8+t)for t in obs) if z==s else [36864]*4)
        for k,p in [('raw',1-2*flat/9),('remote',1-2*flat/9),('unseen',flat/9),
                    ('minimum',1-2*flat/9),('proportional',1/3),('flat',1/3),('one',1),('three',1)]:
            assert abs(float(g[k][i]['p'])-p)<1e-10,(k,i,p)
    for r in read('sensitivity'):
        if r['epsilon']=='0'and r['exposures']=='4':assert float(r['share'])==.9375

def items():
    a1=dict(a.groups('objects'));a2=dict(a.groups('spread'))
    assert len(a1)==14
    for m,g in a1.items():
        for i,r in enumerate(g):
            assert int(r['n'])==12096
            assert 0<=int(r['hit12'])==int(r['hit_useful12'])+int(r['hit_other12'])<=12*12096
            if m in ('raw','remote','flat','unseen'):assert r['pick']==a2[m][i]['picks']
            if m in ('raw','flat','remote','fair','jitter'):
                assert int(r['hit12'])==4032*(9*int(r['pick'])+9)
            if m in ('random_rows','interaction','unwritten'):assert r['pick']==a1['raw'][i]['pick']
            if m=='unwritten':assert int(r['hit12'])==3*12096
    for h,rs in groupby(read('examples'),key=lambda r:int(r['context'])):
        q=list(rs)
        assert len(q)==len(set(r['object']for r in q))==64
        for k in range(6):
            scores=Counter((int(r['object'])>>(2*k)&3,r['answer'])for r in q)
            assert set(scores.values())==({16} if k==int(q[0]['coordinate'])and q[0]['request']==q[0]['source']else {4})
    assert len(read('examples'))==192

if __name__=='__main__':
    if not __debug__:raise SystemExit('Run without -O')
    assert len(set((HERE/'seeds.txt').read_text().split()))==32
    assert len(list(DATA.glob('*.csv')))==19
    for name,gen in [('effects',a.effects),('outcomes',a.lifted),('paired_effects',a.contrasts),
                     ('stationary',t.stationary),('paths',t.paths),('sensitivity',t.signals)]:
        check(name,gen())
    first();chains();waves();items()
    print('Verified 19 tables, late scores, paths, all balanced waves, lesson totals and analytic predictions.')

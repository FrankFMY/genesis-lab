"""Cross-check released counts, policies and selected trajectories. Run without -O."""
import certificate as cert
from model import read,load,Counter,product,R
from coded import route,table,move,reflect,flip
from audit import unique
from joint import bind,trace
from holdout import verify
from dual import generate,test

assert __debug__
def exact():
    left=read('tree.csv'); right=read('second.csv')
    keys=list(right[0])[1:]
    assert len(left)==24 and len(right)==2 and len(keys)==18
    assert len(set((x['case'],x['first'],x['mid'],x['home0'])for x in left))==24
    for v in right:
        for k in keys:
            assert v[k]==sum(w[k]for w in left if w['case']==v['case']),(k,v)
    tot={k:sum(r[k]*r['multiplicity']for r in left)for k in keys}
    assert [tot[k]for k in keys]==[347150336,1987872,909024,451776,384,120746208,92902224,90100240,204320,5166784,437728,2949136,2949136,1941488,249216,2949136,2288768,0]
    assert all(r['multiplicity']==4*r['case'] for r in left)
    assert 3**11*5**12==43248779296875
    print('Exact counters concur on both strata and',len(keys),'outputs')
def hits():
    a=read('holdout.csv',False);cs=read('confirm.csv',False)
    assert len(a)==261
    assert len(set((r['P'],r['M'])for r in a if int(r['main'])))==4
    for ix,key in enumerate(('D0','D1','J0','J1')):
        found=[{k:(v if k=='stream' else int(v))for k,v in x.items()}for x in a if x['stream']==key]
        s=read(key+'_stats.csv')[0]
        assert s['formed']==[23151,23334,46822,46432][ix]
        assert s['N']==[5000000,5000000,10000000,10000000][ix]
        assert s['full']==len(found)==[39,41,93,88][ix]
        assert sum(bool(r['visible'])for r in found)==[14,4,24,26][ix]
        assert sum(r['main']for r in found)==[2,0,1,1][ix]==int(cs[ix]['main'])
        assert sum(r['strong']for r in found)==[1,0,0,0][ix]==int(cs[ix]['strong'])
        for r in found:
            P,M=table(r['P'],3,4,5),table(r['M'],5,5,5)
            ctx=verify(P,M,r)
            assert all(P[h][q]==P[reflect(h)][flip(q)] for h in range(5)for q in range(4))
            assert all(reflect(M[h][i])==M[reflect(h)][j] for h in range(5) for i,j in enumerate([0,2,1,4,3]))
            assert P[4][0]+P[4][3]==3
            ok=[bool(trace(ctx,m,1-m,s)[0][4]) for m in (0,1)for s in (3,0)]
            assert r['main']==bool(ok[0] and r['visible'])
            assert r['strong']==bool(all(ok) and r['visible'])
    w=load('pair13.json')
    assert w['P']==list(map(list,cert.P)) and w['M']==list(map(list,cert.M))
    assert cert.P[3][1]==0 and cert.P[2][1]==1
    assert w['r']['batch']==266 and w['r']['trial']==1129
    for j in w['timing']:
        pattern=j['method']if j['method']!='sim'else 'S'
        z=(3,4,4)
        for v in j['path']:
            assert list(z)==v
            z=cert.block(z,pattern)
        assert list(z)==j['path'][j['cycle']]
    v=[r for r in read('crossed.csv')if r['away']]
    assert len(v)==38 and len(set(r['ix']for r in v))==18 and all(r['other_motion']for r in v)
    print('All 261 sampled D laws, 4 J hits, schedules and 38 interventions checked')
def calibration():
    assert len(read('two.csv'))==32
    assert all([x['both'],x['calibrated'],x['priority']]==[47296,8,4]for x in read('two_stats.csv'))
    for r in read('two.csv'):
        p,w=table(r['policy'],3,4,2),table(r['memory'],2,5,2)
        g=r['G']
        for m,h,q in product(range(2),range(2),range(4)):
            x,k,c,e=move(q,h,m,p,w)
            if q==g: assert (x,k,c)==(g,h,0)
            else:
                assert k==m^r['h0'] and c
                if k==h:assert e==(q^g if q^g!=3 else r['priority'+str(m)])
    for item in generate():test(item)
    c=read('dual.csv');r=read('revealed.csv')
    assert len(c)==192 and sum(d['merge']for d in c)==128
    assert len(r)==384 and len(read('transfer.csv'))==48
    assert {(d['P'],d['M'])for d in r if d['alsoC']}=={(d['P'],d['M'])for d in c if d['merge']}
    assert Counter((d['neutral_active'],d['delayed']) for d in r)=={(1,2):128,(1,0):128,(0,0):64,(0,2):64}
    # Directly check closure under arbitrary physical actions and arbitrary wiring.
    for d in r:
        p,w=table(d['P'],3,4,5),table(d['M'],5,5,5)
        tags=bind(p,w)[1]
        home={(z%4,m):z//4 for m in range(2)for z in [tags[m][0][16],tags[m][0][19]]}
        assert set(home.values())==set(range(4))
        for (g,m),h in home.items():
            for n,act in product([0,1],[0,1,2]):
                assert move(0,h,n,p,w,act)[1]==(home[g,n]if act else h)
    t=read('follow.csv');assert len(t)==56472 and sum(bool(r['two'])for r in t)==11664
    assert not any(d['single']for d in t)
    assert sum(r['two']in (6,9)and r['contrast']==2 for r in t)==184
    print('B, C, D transfer closure and two-pulse test verified')
def coupled():
    r=read('scenarios.csv')
    for s in [0,1]:
        assert [sum(t[k] for t in r if t['sync']==s)for k in ['conflict','conflict_rest','conflict_switch','conflict_strict']]==([225888,0,0,0] if s else [225888,74384,1960,1400])
    t=read('perturb.csv',False);assert len(t)==4248
    for g,counts in [(True,[970,970,900,350]),(False,[12,12,11,3])]:
        assert [sum(int(v['back'])for v in t if v['order']==x and (v['group']=='H')==g) for x in ('AB','BA','AABB','sync')]==counts
    a=[v for v in t if v['group']=='H' and v['order']=='AB']
    assert Counter(sum(int(v['back'])for v in a[i:i+3])for i in range(0,len(a),3))=={3:270,2:80}
    assert sum(int(t['period'])>0 for t in a)==50
    print('H and K scenario counts checked')
def ring():
    r=read('identity.csv')
    ok=[v for v in r if v['permanent']==15]
    dual=[v for v in ok if v['cost']&v['worse']&6==6]
    assert [unique(t)for t in (r,ok,[v for v in ok if v['cost']],dual,[v for v in ok if v['orbitloss']==15],[v for v in dual if v['orbitloss']==15 and v['orbitprice']&v['orbitgrowth']&6==6])]==[71,45,33,6,29,3]
    for n in (3,4):
        z=[v for v in read('strong%d.csv'%n)if v['orbitloss']==15 and v['orbitprice']&v['orbitgrowth']&6==6]
        assert (len(z),len({(v['f'],v['g'],v['s'],v['z'])for v in z}))==((0,0)if n==3 else (38,22))
    assert [Counter((v['free'+u],v['other'+u])for v in read('all256.csv'))for u in ('','_orbit')]==[{(1,0):22,(0,1):17,(1,1):6,(0,0):211},{(1,0):46,(0,1):49,(1,1):66,(0,0):95}]
    assert [[v[k]for k in ('pre','now','other','time')]for v in load('four.json')['trials']]==[[0,0,1,0],[3,4,3,10],[2,4,3,8],[2,2,3,9]]
    print('Ring: finite and unlimited horizons, identity and control totals checked')
if __name__=='__main__':
    exact();hits();calibration();coupled();ring()

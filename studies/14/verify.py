"""Cross-check distributed result files without rerunning the large enumerations."""
from basics import *
from certificate import partition,blocks
from coupled import test2
from race import choose,words
from matched import ballot0,position,event

def numeric(d,ks):return [int(d[k]) for k in ks.split()]
def check_families():
    x=load('family');assert x['all']==850305600 and x['swap']['endpoints']==11520
    a=read('laws');assert len(a)==14400
    qual=[u for u in a if u['quiet']=='1'and u['reach']=='5'and u['pairs']=='20']
    assert len(qual)==2400 and sum(int(u['swaps'])*12 for u in qual)==11520
    z=load('timer')
    assert all(sorted(z[k])==list(I)for k in 'rsuvpq')
    assert words(z['r'])==list(map(tuple,z['signals']))
    x=read('timers');assert len(x)==3125
    assert 24*sum(u['width']=='5' for u in x)==19080
    assert 24*sum(u['strong']=='1' for u in x)==1440
    assert 24*sum(u['strong']==u['swap']=='1' for u in x)==48
    b=read('labelled');assert len(b)==48 and all(u['size']=='60'for u in b)
    for it in b:
        r,s=decode(it['r']),decode(it['s'])
        assert sorted(r)==sorted(s)==list(I)
        order=[power(r,j)[0]for j in I]
        canonical=signature(order.index(s[i])for i in order)
        assert canonical in ('03214','43201')
        assert duration(r,s,2,10)[0]==r[0] and duration(r,s,2,10)[r[0]]==0
    assert any(u['r']==signature(z['r']) and u['s']==signature(z['s'])for u in b)
    print('Both families, 48 labelled timers and symmetry reduction confirmed')
def memory():
    z=load('timer');r,s=z['r'],z['s'];t=position(z)
    assert t==[0,4,1,3,2]
    for ms in ('p','q'):
        assert [t[z[ms][t.index(i)]]for i in I]==[blocks(i,ms)for i in I]
    assert read('twoClockProof')==partition()
    a=read('flat');assert len(a)==625
    assert len(set(u['answers']for u in a))==75
    for i,w in enumerate(a):
        h=decode(w['labels'])
        assert int(w['state'])==i and ballot0(t,h)==w['answers']
        for j,k in enumerate(['idle','a','b','c','d']):
            assert a[int(w[k])]['labels']==signature(tick(h,j-1,r,s))
        for j in range(8):
            assert a[int(w['m'+str(j)])]['labels']==signature(run(h,event(j//2,'pq'[j%2]),r,s))
    for name in ['timer','witness']:
        g=read(name+'States');b=load('balanced')[name];f=Counter(int(x['label'])for x in read(name+'Codes'))
        assert len(g)==625 and len(set(k['labels']for k in g))==625
        assert all(int(x['weight'])==math.prod(f[int(q)]for q in x['labels'])for x in g)
        assert sum(int(x['weight'])for x in g)==b['total']==64**4
        strict=Counter()
        for v in g:
            if '='not in v['responses']:strict[v['responses']]+=int(v['weight'])
        assert len(strict)==24 and len(set(strict.values()))==1
        assert sum(strict.values())==b['strict']
    assert load('minimize')['pairs']['classes']==[75,623,625]
    assert all(d['timesA']=='0123'and d['timesB']=='4123'for d in read('windows'))
    assert [int(r['cycles'])for r in read('phase')]==[2]*120
    assert [sum(int(v['same'])for v in read('jitter')if v['word']==str(i))for i in [0,1]]==[4,7]
    assert all(d['A']=='0'and d['B']=='4'for d in read('other'))
    print('Histories, exact 625-state emulation, common probes, phase effects confirmed')
def checks():
    scores=[]
    for d in read('switch'):
        a=list(map(int,d['masks'].split()));n=len(a);assert int(d['scanned'])==math.comb(64,n)
        best=0
        for p in permutations(range(4)):
            code=sum((p[i]<p[j])<<k for k,(i,j)in enumerate(combinations(range(4),2)))
            best+=6-min((code^v).bit_count()for v in a)
        assert best==int(d['right']);scores.append(best)
    assert scores==[72,100,110,116,121,124]
    route=read('routes')
    m=24**3
    assert len(route)==24
    for row in route:
        assert numeric(row,'n affected changed unrelatedStable affectedStable patchCorrect restoredCorrect shamCorrect rewiringStable hiddenCorrect ties')==[m*u for u in (48,24,24,24,0,48,48,48,8,48,8)]
    print('Switch scores and complete route experiment verified')
def options():
    # Separate direct weighted calculation in delay coordinates over all histories.
    a=read('options');assert len(a)==15
    for d in a:
        x=d['visible'];y=d['actual']
        c=Counter()
        for row in read('timerStates'):
            z=decode(row['times']);w=int(row['weight'])
            if d['sample']=='strict' and len(set(z))<4:continue
            if d['sample']=='uniqueFirst' and z.count(min(z))!=1:continue
            u=min(z[:3])if x=='L'else z[0]
            v=min(z[1:])if x=='R'else z[3]
            c['left'if u<v else 'right'if v<u else 'tie']+=w
        assert [c[k]for k in ('left','right','tie')]==numeric(d,'left right tie')
        if x!='equal':
            assert int(d['wide'])==c['left'if y=='L'else 'right']
            assert int(d['changedRealOnly'])==0 and int(d['accessChanged'])==c['left']+c['right']
            if d['sample']=='strict':assert numeric(d,'changedVisible fastLost')==[1202112,1202112*(x!=y)]
    print('Both visible maps, both physical worlds and duplicate control verified')
def joint():
    z=load('timer');w=load('episode');cfg=w['config'];t=position(z)
    x=test2(cfg,z['r'],z['s']);assert json.loads(json.dumps(x))==w
    assert [j['t']for j in w['path']if j['active']]==[14,44,68]
    assert [signature(t[c]for c in h[0]) for h in (w['path'][68]['h'],w['path'][68]['after'])]==['1320','1324']
    y=read('connections');a=[d for d in y if d['group']=='all']
    assert [numeric(d,'N anyStrict active activeLoop passiveLoop recurs')for d in a]==[[368640,74880,0,0,0,0],[368640,139584,192,0,0,0],[368640,251808,27360,10272,4320,14472]]
    assert all(int(d['anyStrict'])==0 and int(d['liveLoop'])==0 for d in y if d['group']=='cold')
    b=next(d for d in read('autonomy') if d['group']=='seeded')
    assert numeric(b,'N strict flip')==[368640,67464,0]
    for i,key in enumerate(['closed','coupled']):
        assert sum(1 for _ in (RDIR/(key+'.csv')).open())==[414721,1244161][i]
    assert [numeric(d,'states locked radius reduced')for d in read('independent')]==[[2497,125,7,697],[2499,125,7,699]]
    for d in read('drift'):
        assert int(d['flipping'])==0
        if d['shared']==d['gap']=='0':assert numeric(d,'classes recurrent quiet locked')==[1,35,0,35]
        else:assert d['quiet']==d['classes']
    assert all(int(d['changingComponent'])==0 for d in read('classes'))
    for i,d in enumerate(read('bounds')):
        v=int(d['scale'])
        for k,ref in [('p',[.255109858,.248734267,.335402005,.319219074]),('t',[106.311899,104.195582,115.652735,110.280236])]:
            lo,hi=int(d[k+'Lo'])/v,int(d[k+'Hi'])/v
            assert 0<=hi-lo<1.1e-8 and abs(ref[i]-hi)<1e-6
    print('Episode, independent graph, bounds and schedules verified')
if __name__=='__main__':
    assert __debug__
    check_families();memory();checks();joint();options()

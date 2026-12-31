"""Check aggregate counts, paired histories, exact tables, bins and per-start records."""
from common import read,HERE
from contrast import contrasts
from analyze import aggregate,intervals,names
from theory import stationary,latent,tables,bounds

if not __debug__:raise SystemExit('Run without -O')
for name,fn in [('contrast',contrasts),('summary',aggregate),('intervals',intervals),('stationary',stationary),
                ('latent',latent),('exact_cells',tables),('limits',bounds)]:
    assert read(name)==[{k:str(v)for k,v in x.items()}for x in fn()],name

def tot(rows,key):return sum(int(r[key]) for r in rows)
def sub(rows,**kw):return [r for r in rows if all(r[k]==str(v)for k,v in kw.items())]
def one(rows,**kw):
    r,=sub(rows,**kw)
    return r
def stats(v):
    u={k:int(x)for k,x in v.items()if k!='mode'}
    if 'E'in u:assert u['W']+u['E']+u['N']==u['n']
    if 'checks'in u:assert u['checks']==u['W']+u['E']==u['echoes']+u['contradictions']
    assert u['right']-u['prior']==u['fixes']-(u['harm']if 'harm'in u else u['changes']-u['fixes'])
    assert all(0<=x<=u['n']for k,x in u.items()if k not in ('end','block','stage','weak','conflict'))
    if 'test_W'in u:assert all(u['test_'+x]<=u[x]for x in 'WEN')
    if 'adopt'in u:assert u['adopt']<=u['contradictions']

assert len(set((HERE/'seeds.txt').read_text().split()))==32
total=0
for name,t,ncells in zip(names,[8192,6144,16384,32768,32768,49152],[4,3,2,2,2,6]):
    summary=read(name)
    bins=read(name+'_bins')
    starts=read(name+'_starts')
    m='minus_plus'if name=='active'else 'main'
    for r in bins+summary:stats(r)
    modes=set(r['mode']for r in summary)
    for mode in modes:
        a=sub(summary,mode=mode)
        assert len(a)==ncells and tot(a,'n')==t*256
    assert tot(bins,'n')==t*512
    total+=t*512*len(modes)
    for r in sub(summary,mode=m):
        part={k:v for k,v in r.items()if k in ('block','stage','weak','conflict')and (k!='conflict' or name!='pairs')}
        b=one(bins,**part,end=max(int(v['end'])for v in bins))
        assert all(r[k]==b[k]for k in r if k!='mode'),(name,part)
    for u in set(row.get('mode',m)for row in starts):
        rows=[v for v in starts if v.get('mode',m)==u]
        a=sub(summary,mode=u)
        for side in ([None]if name in names[:2]else [0,1]):
            h={}if side is None else {'weak' if name=='consensus'else 'conflict':side}
            x,y=sub(rows,**h),sub(a,**h)
            assert sorted(int(v['id']) for v in x)==list(range(512))
            if name in names[:2]or name=='consensus':
                col='stage' if name=='consensus'else 'block'
                for v in y:
                    k='closed' if name=='first' and v[col]=='2'else 'w'+v[col]
                    assert tot(x,k)==int(v['W'])
                if name=='first':y=[v for v in y if v['block']!='2']
            for k in set(x[0])&set(y[0])-{'id','mode','conflict','weak','block','stage'}:
                assert tot(x,k)==tot(y,k),(name,u,k)
            if name=='consensus':
                assert tot(x,'uniform')==tot(sub(summary,mode='fair',**h),'right')
                assert tot(x,'shadow')==tot(sub(summary,mode='synthetic',**h),'right')
    print(name,len(modes),'conditions checked')

for name,ids in [('option',['blocked','free_noise','free_perfect']),
                 ('match',['blocked','decoy','mirror']),
                 ('consensus',['blocked','synthetic','accept'])]:
    for mode in ids:
        x=one(read(name+'_twin'),mode=mode)
        assert x['n']==x['actions']==x['records']
x=one(read('paired'),mode='blocked')
assert x['n']==x['identical_actions']==x['identical_records']
for name in ['frozen','match_frozen','active_frozen']:
    for r in read(name):assert sum(int(r[k+'6'])for k in 'WEN')==6*int(r['n'])
for r in read('match'):
    x=sub(read('match_cells'),mode=r['mode'],conflict=r['conflict'])
    assert len(x)==24
    for i,k in enumerate('WEN'):assert tot(sub(x,motor=i),'n')==int(r[k])
for r in read('consensus'):
    if r['mode']=='main':
        v=one(read('consensus'),mode='synthetic',stage=r['stage'],weak=r['weak'])
        assert all(v[k]==r[k]for k in 'W E N other checks echoes contradictions adopt matched_Z'.split())
        assert v['right']==r['shadow_right']
print('Genesis 23 checks passed.',total,'simulated episodes, including paired controls.')

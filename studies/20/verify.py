"""Inspect the distributed results without running the large C++ samples."""
from common import F,HERE,DATA,read
import analysis20 as a
import theory as t
from collections import Counter
from itertools import groupby

def match(name,data):
    rows=[{k:str(v)for k,v in r.items()} for r in data]
    assert rows==read(name),name

def tape():
    cells=[[0]*8 for _ in range(8)]
    visits=[0]*8
    totals=[[0,0,0] for _ in range(3)]
    logs=read('tape')
    assert len(logs)==12288
    tries=0
    for i,r in enumerate(logs):
        assert i+1==int(r['round'])
        b=int(r['signals'])
        p,z,x,y,base,hint=[b>>k&1 for k in range(5,-1,-1)]
        block=i//4096
        words=r['proposals']
        assert words and len(words)%3==0
        for j in range(0,len(words),3):
            u=int(words[j:j+3],16)
            def pulse(k):
                w=u>>(2+4*k)&1
                row=4*(u&1)+2*(u>>1&1)+w
                value=cells[row][u>>(3+4*k)&7] or 2*(u>>(10+k)&1)-1
                return value*(2*w-1)
            assert (pulse(0)==pulse(1))==(j==len(words)-3)
            tries+=1
        assert p==u&1
        addr=4*p+2*z
        for pro,bank in [(base,cells[addr]+cells[addr+1]),(hint,cells[addr+x])]:
            assert sum(bank)*(2*pro-1)>=0
        addr+=x
        cells[addr][visits[addr]%8]=2*y-1
        visits[addr]+=1
        if i%4096>=2048:
            for k,evt in enumerate([p==block%2,base==y,hint==y]):totals[block][k]+=evt
    for i,r in enumerate(read('lives_KS')[:3]):
        assert totals[i]==[int(r[k])for k in ('picked','base_hits','hint_hits')]
    print('Replayed',tries,'proposals across all 12,288 recorded rounds.')

def check():
    assert len(list(DATA.glob('*.csv')))==28
    seeds=(HERE/'seeds.txt').read_text().split()
    assert len(set(seeds))==len(seeds)==32
    for key,gen in [('stationary',t.steady),('wiring',t.wires),('private_law',t.private_law),
                    ('rarity',t.isolate),('predicted',t.prediction),('diagnostic',t.diagnostic),
                    ('summary',a.series),('recovery_summary',a.recover),('private',a.witness),
                    ('ordinary',a.ordinary)]:match(key,gen())
    period=read('late')
    assert len(period)==39 and len(read('controls'))==5120
    assert len(read('curve'))==13*3*13
    for m in ['KR','KS','KF']:
        data=read('lives_'+m)
        assert len(data)==1536
        for i,r in enumerate(data):
            assert (int(r['id']),int(r['block']))==divmod(i,3)
            assert int(r['first_port'])==(i//3+i%3)%2
        for j in range(3):
            s=next(x for x in period if x['mode']==m and int(x['block'])==j)
            assert all(sum(int(x[v])for x in data[j::3])==int(s[v]) for v in ['base_hits','hint_hits'])
        if m=='KR':
            denied=[x for x in read('controls') if x['mode']=='denied']
            assert all(r['picked']==denied[i//3]['pick'+r['block']]for i,r in enumerate(data))
    for k in ('curve','transient'):
        for (m,j),rs in groupby(read(k),lambda r:(r['mode'],r['block'])):
            rows=list(rs)
            assert [int(r['end'])for r in rows]==[2**i for i in range(13)]
            assert sum(int(x['n'])for x in rows)==4096*512
            if k=='curve':
                ref=next(r for r in period if r['mode']==m and r['block']==j)
                assert all(ref[t]==rows[-1][t]for t in ('n','chosen_first','base_hits','hint_hits'))
            else:
                group='repair' if m in ('automatic','free') else 'internal'
                data=[r for r in read(group) if r['mode']==m and r['block']==j]
                for col in ('n','port','route','base_hits','hint_hits'):
                    assert int(rows[-1][col])==sum(int(x[col])for x in data)
    assert len(read('repair'))==5120 and len(read('internal'))==4608
    mem=read('internal')
    for u,v in zip(mem[:1536],mem[3072:],strict=True):
        assert all(u[k]==v[k]for k in ['block','id','port','base_hits'])
        assert v['base_hits']==v['hint_hits']
    assert all(r['choices_equal']==r['data_equal']==r['rounds']=='2097152' for r in read('coupling'))
    assert sum(int(r['rounds'])for r in read('coupling'))==8388608
    assert sum(int(r['matched_rows'])for r in read('audit'))==4608
    assert sum(int(r['matched_tape'])for r in read('audit'))==12288
    eq=next(x for x in read('stationary')if x['slots']=='8')
    for r in read('summary'):
        m=r['mode']
        k={'KF':'KR','FR':None,'denied':'KR'}.get(m,m)
        expected=float(eq[k]) if k in eq else .5
        assert abs(float(r['mean'])-expected)<.002
    for r,p in zip(read('stress'),read('predicted'),strict=True):
        assert r['mode']==p['mode']
        assert abs(int(r['pick0'])/int(r['rounds'])-float(p['choose0']))<.002
    for mode in ('echo','linked','equal','reverse'):
        for i,g in groupby(read('cells_'+mode),lambda r:r['id']):
            items=list(g)
            assert len(items)==8
            if mode in ('equal','reverse'):
                for r in items:
                    conflict=int(r['private'])^int(r['flip']) in (1,2)
                    assert int(r['visits'])==(256 if mode=='reverse' and conflict else 64)
            else:assert sum(int(r['visits'])for r in items)==8192
    assert sum(int(r['passes']) for r in read('wiring'))==2
    assert all(int(x['both_strict'])==512 for x in read('private') if x['rule']=='linked')
    assert [int(x['all_three'])for x in read('summary')[:3]]==[512]*3
    print('Verified 28 result tables, paired controls, exact calculations and summary rows.')
if __name__=='__main__':
    if not __debug__:raise SystemExit('Run without -O')
    tape();check()

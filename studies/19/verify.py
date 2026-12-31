"""Recheck archived data, including all successful neutral lives and late block scores."""
import csv
from collections import Counter,deque
from common import read,DATA,F,HERE
import physical, laws, summaries, certificate

def equal(name,rows):
    calc=[{k:str(v)for k,v in x.items()}for x in rows]
    assert read(name)==calc,name

def check():
    assert len((HERE/'seeds.txt').read_text().split())==12
    assert len(list(DATA.glob('*.csv')))==22
    equal('motors',physical.grid())
    equal('replay',physical.replay())
    traces=read('replay')
    for r in read('development'):
        tag,t=r['condition'],int(r['age'])
        assert sum(x['condition']==tag and int(x['age'])<=t for x in traces)==int(r['pass'])
        if t==512:
            fixed=[int(x['lives'])for x in read('fixed')if x['condition']==tag]
            assert sum(fixed)==int(r['n'])==10**6 and fixed[12]==int(r['complete'])
            assert [int(r[j])for j in ('pass','mirror')]==dict(drift=[43,36],stable=[0,0],fast=[36,52])[tag]
    for r in read('general'):
        k=int(r['k'])
        assert int(r['all_reached'])==certificate.connected(k)
        assert int(r['passes'])==certificate.total(k) and int(r['tables'])==(4*k*k)**k
    for r in read('census'):
        if r['test']=='recursive':assert int(r['matches'])==certificate.total(int(r['k']))
    for x in read('windows'):
        assert F(x['min_error'])==F(2,3*2**int(x['m']))
    equal('stationary',laws.cases())
    equal('steps',laws.steps())
    deviations=[]
    refs={(F(r['h']),F(r['e']),r['world']):r for r in read('stationary') if r['model']=='revision'}
    for r in read('simulation'):
        s=refs[F(int(r['h16']),16),F(int(r['e16']),16),r['world']]
        for x,y in [('hits','control'),('checks','check'),('D','D')]:
            deviations.append(abs(F(int(r[x]),int(r['n']))-F(s[y])))
    assert len(deviations)==54 and max(deviations)<F(1,500)
    print('Maximum absolute simulation deviation',float(max(deviations)))
    equal('summary',summaries.experiments())
    equal('comparison',summaries.costs())
    equal('gain',summaries.sensitivity())
    equal('binomial',summaries.analytic())
    assert [int(x['primary']) for x in read('summary')]==[190,0,1,0,191,0,0,189]
    equal('interval',[dict(condition=r['condition'],n=r['n'],success=r['pass'],
         **summaries.wilson(int(r['pass']),int(r['n'])))for r in read('development') if int(r['age'])==512])
    blocks=read('blocks')
    assert len(blocks)==7*576
    for r in blocks:
        g=0 if r['mode']=='tie0' else 32
        assert int(r['checks'])<=int(r['hits'])<=65536
        for j,c in enumerate(r['profiles']):
            w=int(r[f'w{j:03b}'])
            assert abs(w)<=128
            assert int(c)==(int(w>=-g)+int(w>g) if g else 2*int(w>0))
    assert Counter(''.join(i['world']for i in life)for life in summaries.by_life(blocks[:576]))=={
        w:32 for w in ['012','021','102','120','201','210']}
    for life in summaries.by_life(read('return')):
        assert life[0]['world']==life[2]['world']!=life[1]['world']
        for r in life:
            assert 32768<=int(r['length'])<=65535
            for key in ['001','110']:
                w=int(r['w'+key])
                assert int(r['p'+key])==int(w>=-32)+int(w>32)
    assert len(read('adjustment'))==153
    for r in read('adjustment'):
        assert sum(int(r[z])for z in ('C0','D','C1'))==int(r['n'])==64
    for w in range(3):
        actual=[x for x in blocks[:576]if int(x['world'])==w]
        for j,key in enumerate(['C0','D','C1']):
            assert sum(int(x[key])for x in read('adjustment')if int(x['to_world'])==w
                       and x['age']=='65536')==sum(int(x['profiles'][1])==j for x in actual)
    assert len(read('spontaneous'))==42
    assert [int(r['to_D'])for r in read('spontaneous')[:6]]==[0,0,21230,21280,0,0]
    queue=deque(maxlen=128)
    example=read('example')
    for j,x in enumerate(example):
        assert sum(queue)==int(x['old_sum'])
        assert abs(sum(queue))<=32 or int(x['first'])==int(sum(queue)>0)
        queue.append(2*int(x['second'])-1)
        assert sum(queue)==int(x['new_sum'])
        if j==len(example)-1 or example[j+1]['block']!=x['block']:
            assert sum(queue)==int(blocks[int(x['block'])]['w001'])
    print('Verified 79 traces, 22 CSV files, 4,032 study blocks and 576 return blocks.')

if __name__=='__main__':
    if not __debug__:raise SystemExit('Run without -O')
    check()

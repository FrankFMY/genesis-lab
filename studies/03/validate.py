from worlds import *
from study import sample
from agent import learner
import csv, json, unittest, itertools
from pathlib import Path
from freeze import manifest
def read(name):
    with open(name+'.csv') as f:return list(csv.DictReader(f))

def equivalent(u,v,k):
    # Alternative to BFS. Repeated partition refinement in a disjoint union.
    c,a=u;d,b=v
    n=len(c)
    rows=list(a)+[tuple(n+j for j in w) for w in b]
    x=list(c)+list(d)
    while True:
        ids={}
        z=[]
        for i,row in enumerate(rows):
            key=(x[i],tuple(x[j] for j in row[:k]))
            z.append(ids.setdefault(key,len(ids)))
        if z[0]!=z[n]:return False
        if len(set(z))==len(set(x)):return True
        x=z
class Lab(unittest.TestCase):
    def test_digest(self):
        self.assertEqual(json.loads(Path('frozen.json').read_text()),manifest())
    def test_draw(self):
        d=json.loads(Path('draw.json').read_text())
        self.assertEqual(random.Random(d['seed']).sample(d['menu'],2),d['draw'])
    def test_closed_twin(self):
        for r in read('test'):
            if r['family']!='twin_closed' or r['policy']!='target' or r['budget']!='5000':continue
            u,tag=make(r['family'],int(r['world_seed']))
            n=int(tag);k=int(r['buttons'])
            self.assertEqual(counts(u,k),(2*n,n))
            # Quotient by distance along button 0; the 3rd moves +2 or -2.
            c=tuple([u[0][0]]+[1-u[0][0]]*(n-1))
            candidates=[(c,[((i+1)%n,(i-1)%n,(i+j)%n) for i in range(n)]) for j in [2,-2]]
            v=next(v for v in candidates if equivalent(u,v,k))
            transcripts=[]
            for w in (u,v):
                log=[]
                execute(learner(k,5000,'target',int(r['bot_seed'])),w,log)
                transcripts.append(log)
            self.assertEqual(*transcripts)
    def test_shift(self):
        for r in read('test'):
            if r['family']=='twin_open':
                self.assertEqual(int(r['minimum']),int(r['tag'])*(int(r['buttons'])-1))
    def test_protocol(self):
        key=int(Path('test.seed').read_text())
        trials=sample(key,120)
        rows=read('test')
        self.assertEqual(len(rows),len(trials))
        for r,t in zip(rows,trials):
            self.assertEqual(list(r.values())[:7],list(map(str,t)))
    def test_rerun(self):
        for r in read('test'):
            world,_=make(r['family'],int(r['world_seed']))
            k=int(r['buttons'])
            log=[]
            model,cost,h,status=execute(learner(k,int(r['budget']),r['policy'],int(r['bot_seed'])),world,log)
            self.assertEqual(cost,sum(len(w)+1 for w,y in log))
            self.assertEqual(cost,int(r['spent']))
            self.assertEqual(equivalent(world,model,k),bool(int(r['exact'])))
            if r['witness']!='-':
                w=tuple(map(int,r['witness']))
                self.assertNotEqual(runword(world,w),runword(model,w))
    def test_delay(self):
        rows=read('lag')
        for a,b in zip(rows[::2],rows[1::2]):
            if a['policy']=='passive':
                self.assertEqual(a['largest'],b['largest'])
                self.assertEqual(a['estimate'],b['estimate'])
    def test_rare(self):
        self.assertEqual(sum(r['exact']=='1' and r['method']=='cycle14' for r in read('rare')),639)
if __name__=='__main__':unittest.main(verbosity=2)

import unittest,csv,json
from maplab import *
from optimum import solve
from robust import perform
from collections import Counter
def read(name):
    with open(name+'.csv') as f:return list(csv.DictReader(f))

class Check(unittest.TestCase):
    def test_return(self):
        with open('shortest_trees.json') as f:plans=json.load(f)
        for i,(g,l) in enumerate(maps()):
            p=plans[str(i)]
            for h in range(64):
                for e in range(-1,6):
                    k='65535/0/6'
                    u=t=0
                    while p['tree'][k][0]:
                        q,z,o=p['tree'][k]
                        w=p['words'][q]
                        y=travel(g,h,w)
                        k=(z,o)[y^(t==e)]
                        self.assertEqual(travel(g,h,w+[-j for j in w[::-1]]),0)
                        t+=1
                        u+=len(w)*2
                    self.assertLessEqual(t,6)
                    self.assertLessEqual(u,44)
                    self.assertEqual(p['tree'][k][1],int(reach(g,h)>3))
    def test_dist(self):
        for s in range(16):
            for e in range(-1,7):
                self.assertEqual(decode(HAM,[parity(s&q)^(i==e) for i,q in enumerate(HAM)]),[s])
    def test_cover(self):
        vals=read('worlds')
        self.assertEqual(Counter(x['reachable'] for x in vals),{'3':104,'6':1560})
    def test_depth(self):
        self.assertEqual(solve([1]*16)[0],6)
    def test_pair(self):
        vals=[x for x in read('pairs') if x['mode']=='mirror_noise']
        self.assertEqual(len(vals),2000)
        for x,y in zip(vals[::2],vals[1::2]):
            self.assertEqual(x['score'],y['score'])
            self.assertNotEqual(x['exact'],y['exact'])
    def test_seeds(self):
        sets={}
        for fn in ['noisy','fresh']:
            for r in read(fn):sets.setdefault(r['phase'],set()).add(int(r['seed']))
        self.assertEqual(sum(map(len,sets.values())),len(set.union(*sets.values())))
    def test_robust(self):
        n=0
        with open('redundancy.csv') as f:
            for r in csv.reader(f):
                if n:self.assertEqual(r[-1],'True')
                n+=1
        self.assertEqual(n-1,122304)
if __name__=='__main__':unittest.main()

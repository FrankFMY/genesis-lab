import unittest, csv
from itertools import product, permutations
from genesis import canonical,graph,signature,trial
from controls import alias
from directed import simulate
def compare(g,c,h,d):
    # independent search for distinguishing words
    stack=[(0,0)]
    visited=set()
    while stack:
        x,y=stack.pop()
        if c[x]!=d[y]:return False
        if (x,y) not in visited:
            visited.add((x,y))
            stack.extend(zip(g[x],h[y]))
    return True

class Test(unittest.TestCase):
    def test_partition(self):
        with open('classes.csv') as f:
            import ast
            worlds=[(ast.literal_eval(r['transitions']),tuple(map(int,r['color'])),int(r['active'])) for r in csv.DictReader(f)]
        self.assertEqual(len(worlds),1254)
        for i,(g,c,p) in enumerate(worlds):
            for h,d,q in worlds[:i]:
                self.assertEqual(compare(g,c,h,d),p==q)
    def test_beacon(self):
        n=4
        for a,b in product(permutations(range(n)),repeat=2):
            g=graph(a,b)
            if len(canonical(g,[0]*n))==n:
                self.assertEqual(trial(g,n,audit=True)[0],'correct')
    def test_covers(self):
        for p,q in [(6,6),(4,6),(3,4)]:
            k=alias(12,p,q)
            self.assertEqual(k,alias(k[0],k[0],k[0],'tables'))
    def test_directed_all(self):
        n=4
        count=0
        for t in product(range(n),repeat=2*n):
            g=list(zip(t[::2],t[1::2]))
            for root in range(n):
                visited={root}
                for _ in range(n):
                    visited |= {v for u in visited for v in g[u]}
                if len(visited)<n:break
            else:
                count+=1
                status,t=simulate(g,0,n,2*n*n,False,0)
                self.assertEqual(status,'exact')
                self.assertLessEqual(t,2*n*n)
        print('Strongly connected directed four-site tables:',count)
        self.assertGreater(count,0)
    def test_summary(self):
        with open('trials.csv') as f:
            rows=list(csv.DictReader(f))
        self.assertTrue(all(int(r['steps'])==1+int(r['reads'])+int(r['moves']) for r in rows))
        self.assertTrue(all(int(r['estimate'])*2==int(r['n']) for r in rows if r['mode']=='mirror'))
if __name__=='__main__':unittest.main()

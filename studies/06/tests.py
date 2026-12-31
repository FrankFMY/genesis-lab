import unittest, csv,json,random
from pathlib import Path
from decision import *
import monitor as mon,game,learn,loop,dynamics as dyn,robust,verify4
def counts(path):
    with open(path) as f:return list(csv.DictReader(f))
class Tests(unittest.TestCase):
    def test_pair_criterion(self):
        for w,n in census():
            self.assertEqual(all((a^b)&~(w[a]^w[b]) for a,b in combinations(X,2)),min(n)==max(n)==1)
    def test_counts(self):
        self.assertEqual((len(W),len(C),len(N),sum(map(fixed,C))),(744,680,64,488))
        self.assertEqual(len(set(W)),744)
    def test_minimal_witnesses(self):
        self.assertEqual(set(int(r['audit_class_mask']).bit_count() for r in counts('laws.csv')[:680]),{2})
        self.assertEqual(set(int(r['audit_class_mask']).bit_count() for r in counts('laws.csv')[680:]),{3})
        self.assertEqual(set(int(r['audit_any_mask']).bit_count() for r in counts('laws.csv')[:680]),{4})
    def test_decision(self):
        for kind in ['class','id']:
            self.assertEqual(tree(kind)(ALL)[0],4)
            self.assertEqual(fixed_design(kind)[0],4)
    def test_erasure_and_error(self):
        for g in product(range(16),repeat=3):
            w=table(g)
            self.assertEqual(learn.restore({x:w[x] for x in learn.E}),w)
        for w in W[::7]:
            for a in X:
                for r in range(1,8):
                    v=list(w);v[a]^=r
                    self.assertEqual(learn.correct_with_read(w,tuple(v)),w)
    def test_assembly(self):
        mask=loop.merges()
        self.assertTrue(((mask[680:]==0).sum(axis=(1,2,3))==768).all())
        self.assertTrue(((mask[680:]>1).sum(axis=(1,2,3))==768).all())
        self.assertEqual((mask==1).all(axis=(1,2,3)).sum(),8)
    def test_naive_cycle(self):
        self.assertEqual(dyn.fate(game.T,1),(3,0))
        self.assertEqual(dyn.details(game.T)[0],6)
    def test_sync3(self):
        self.assertEqual(sum(r['failed_starts']=='0' for r in counts('words.csv')),18)
        for w in W:
            for start in range(8):
                x=start
                for c in 'ABACABA':
                    i='ABC'.index(c);x=(x&~(1<<i))|(w[x]&(1<<i))
                self.assertEqual(x,w[x])
    def test_four_results(self):
        self.assertEqual(json.loads(Path('check4.json').read_text())['words'],265721)
        self.assertEqual(sum(int(v['starts']) for v in counts('periods4.csv')),5541744*16)
        self.assertTrue('PASS ABACABADABACABA' in Path('four.txt').read_text())
    def test_probe_coverage_small(self):
        for h in range(1,10):
            for r in range(1,min(4,h)+1):
                for k in range(h+1):
                    got=mon.optimum(h,k,r)
                    d=next((d for d in range(1,h+1) if any(all(sum(t in sel for t in range(a,a+d))>=r for a in range(1,h+2-d)) for sel in combinations(range(1,h+1),k))),h+1)
                    self.assertEqual(got,d)
                    seq=mon.plan(h,k,list(range(r)))
                    for a in range(1,h+2-d):
                        self.assertEqual({i for t,i in seq if a<=t<a+d},set(range(r)))
    def test_monitor_against_trajectories(self):
        rng=random.Random(137)
        for j in range(100):
            w=rng.choice(C);v=rng.choice(N)
            if j%2:w,v=v,w
            seq=mon.plan(300,12,mon.sets(w))
            for method in (seq,[(a*25,rng.randrange(8)) for a in range(1,13)]):
                gaps=[];silent=0
                for onset in range(1,301):
                    t=next((t for t,x in method if t>=onset and v[x]!=w[x]),301)
                    gaps.append(t-onset);silent+=t==301
                    if t<=300:self.assertEqual(learn.restore({x:v[x] for x in learn.E}),v)
                self.assertEqual(mon.brute_gaps(300,method,w,v),(max(gaps),sum(gaps),silent))
    def test_all_composed_fixedpoints(self):
        out=set(tuple(w[y] for y in m) for w in W for m in maps)
        self.assertEqual(out,set(W))
    def test_leakage(self):
        for i in range(334):
            loss=i/1000
            self.assertAlmostEqual(game.leakage(loss)[0],1-loss)
        for row in counts('game_trials.csv'):self.assertEqual(row['target'],row['leaked'])
    def test_minimax_game(self):
        for k in range(1,4):
            scores=[game.classically_attainable(z) for z in combinations(X,k)]
            self.assertEqual(min(scores),min(k,2))
        self.assertEqual(game.classically_attainable(tuple(X)),6)
    def test_calibration(self):
        self.assertEqual(robust.cutoff(2/3,120,.001),96)
        self.assertEqual(robust.cutoff(1-robust.lower(35)),114)
    def test_renewal(self):
        for row in counts('sources.csv'):
            self.assertEqual(int(row['A'])+int(row['C']),int(row['correct']))
            self.assertLess(abs(float(row['fraction'])-float(row['prediction'])),.01)
if __name__=='__main__':unittest.main(verbosity=2)

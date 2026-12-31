import unittest, itertools, math
from fractions import Fraction as F
import pandas as pd
import shock,analyze,patterns,panel,combine,scaling
class Checks(unittest.TestCase):
    def test_strict_clock(self):
        self.assertEqual(analyze.clock("450124042113032431"),4)
        self.assertEqual(analyze.clock("400"),-1)
        self.assertEqual(analyze.clock("000"),-1)
    def test_minimum_six(self):
        # wait for first 1, use next bit to route into the phase cycle 0011
        genes=[(4,0,1),(4,2+1,2+0)]
        for w in range(4):genes.append((w//2,2+combine.step(w),0))
        st=''.join(''.join(map(str,g)) for g in genes)
        self.assertEqual(analyze.clock(st),4)
    def test_oracle(self):
        self.assertAlmostEqual(analyze.oracle(0),1-.4/256)
        self.assertAlmostEqual(analyze.oracle(50),.8)
        self.assertAlmostEqual(analyze.oracle(12),.84)
    def test_bound_small(self):
        for h in range(1,10):
            for q in (F(0),F(1,100),F(1,4),F(1,2)):
                for s in (1,3,h):
                    best=F(h)
                    for mask in range(1<<h):
                        path=[i+1 for i in range(h) if mask>>i&1]
                        if any(v-u>s for u,v in zip([0]+path,path)):continue
                        best=min(best,shock.schedule(path,h,q))
                    self.assertEqual(best,shock.bound(s,h,q)[0])
    def test_deterministic(self):
        self.assertEqual(shock.bound(24),(F(4053,3200),(24,)))
        self.assertEqual(shock.bound(256)[0],F(52757,64000))
        self.assertEqual(shock.bound(21)[0],F(257,200))
        self.assertEqual(shock.bound(35)[0],F(143,128))
    def test_fair_bits(self):
        for h in range(1,10):
            for m in (1,2,3,6):
                a=b=0
                for path in itertools.product((0,1),repeat=h):
                    k=age=0
                    for bit in path:
                        k=(k+1)*bit
                        if k==m:a+=1;k=age=0
                        else:age+=1
                        b+=age
                self.assertEqual(shock.exact(shock.runs(m),h),(F(a,2**h),F(b,h*2**h)))
    def test_all_words(self):
        goal=shock.exact(shock.runs(6))
        for w in itertools.product('01',repeat=6):
            self.assertEqual(shock.exact(patterns.machine(''.join(w))),goal)
        self.assertTrue(shock.bound(36)[0]<goal[0]/5+goal[1]/100<shock.bound(35)[0])
    def test_panel_bound(self):
        for h in (24,64,256):
            for a in (0,10,100,500):
                self.assertAlmostEqual(panel.floor24(h,a,20),float(shock.bound(24,h,F(a,10000))[0]))
    def test_scaling(self):
        self.assertAlmostEqual(scaling.scaled(6)[-2],1.107773124019856)
    def test_selection(self):
        d=pd.read_csv('results.csv',dtype={'dna':str})
        f=d[(d.S==12)&(d.p==0)]
        a=f[f.clock]
        self.assertEqual(len(a),34)
        self.assertTrue(((a.method=='evo')&(a.invert_acc==0)&(a.reset_acc==1)&(a.fast_acc==.5)).all())
        self.assertTrue((d.fake_acc==.5).all())
    def test_combination(self):
        clk,g=combine.get_parts()
        for delta in (1,2,3):
            self.assertAlmostEqual(combine.combine(clk,g,'none',q=1.,delta=delta)[1],128.5 if delta==2 else 64.25)
        self.assertAlmostEqual(combine.combine(clk,g,'invert')[-1],1.507773124019856)
    def test_combine_brute(self):
        # Noisy schedule at short horizon, run every tape, jump time and phase
        h=8;clk,gate=combine.get_parts()
        for delta in (1,2,3):
            total=0
            for w0 in range(4):
                for j in range(h):
                    for tape in itertools.product([0,1],repeat=h):
                        w=w0;s=0;z=0;loss=0
                        for t in range(-2,h):
                            if t==j:w=combine.shift(w,delta)
                            x=w//2
                            m,a,b=clk[s]
                            if m==4:
                                loss+=1;s=(a,b)[x]
                            else:
                                edge=gate[2*z+tape[t]]
                                z=edge//2;s=a
                                if edge%2:
                                    loss+=1
                                    if m!=x:z=0;s=clk[0][1+x]
                                elif m!=x:loss+=5
                            w=combine.step(w)
                        total+=loss
            self.assertAlmostEqual(total/(5*4*h*2**h),combine.combine(clk,gate,'reuse',H=h,q=1.,delta=delta)[2])
if __name__=='__main__':unittest.main(verbosity=2)

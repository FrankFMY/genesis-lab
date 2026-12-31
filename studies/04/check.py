import unittest, json,random,itertools
from analyze import read
from experiment import *
from expand import tour
from freeze import manifest
from followup import replay
from agent import Version,ALL,CYCLE

class Audit(unittest.TestCase):
    def test_hash_and_random(self):
        self.assertEqual(json.loads(Path('frozen.json').read_text()),manifest())
        d=json.loads(Path('draw.json').read_text())
        self.assertEqual(random.Random(d['seed']).sample(d['menu'],2),d['draw'])
    def test_contexts(self):
        rng=random.Random(434)
        for t in range(6):
            for x in range(64):
                seq=tour(7,t,x,rng)
                seen=set()
                for i,a in enumerate(seq):
                    x=(x*2+a)%128
                    seen.add(((t+i)%6,x))
                self.assertEqual(len(seen),768)
    def test_rows(self):
        rows=read('test')
        self.assertEqual(len(rows),16200)
        for r in rows:
            v=int(r['set_hex'],16)
            self.assertTrue(v>>int(r['truth'])&1)
            self.assertEqual(int(r['correct']),int(v.bit_count()==1))
            self.assertLessEqual(int(r['checks']),6)
    def test_catalog(self):
        self.assertEqual(len(KEYS),725)
        for h,(m,v,p,j) in FORMS.items():
            for i in range(384):
                r,x=divmod(i,64)
                self.assertEqual(h>>i&1,int(x&m==v and r%p==j))
    def test_direct(self):
        # Independent enumeration of every switch date using cumulative primary
        # and reference mismatch counts, no bit-parallel updating.
        key=int(Path('test.seed').read_text())
        for f,i,s,b,pol in schedule(key,150):
            if i>=2 or pol not in ('target_smart','random_fixed','target_none'):continue
            log=execute(world(f,s),pol,b)
            x=0
            for a in WARM:x=(2*x+a)%64
            ctx=[]
            for t,(a,y,z,_,_) in enumerate(log,1):
                x=(x*2+a)%64;ctx.append((x,t,y,z))
            got=0
            for idx,(h,src) in enumerate(KEYS):
                m,v,p,j=FORMS.get(h,(0,0,1,0))
                prior=[];post=[]
                for x,t,y,z in ctx:
                    yhat=int(idx>0 and x&m==v and t%p==j)
                    prior.append(y+2*int(z==1))
                    post.append((y!=yhat)+2*int(z!=None and z!=yhat*(src=='world')))
                e=sum(post)
                for k in range(32):
                    if e<=1:got|=1<<idx;break
                    e+=prior[k]-post[k]
            self.assertEqual(got,log[-1][3])
    def test_full(self):
        for f in ['economy','expand']:
            data=read(f)
            self.assertEqual(len(data),1800)
            self.assertTrue(all(int(r['correct_with_source'])==1 and int(r['read'])<=1 for r in data if int(r['forced'])))
    def test_guarantee(self):
        rows=read('distance')
        self.assertEqual(len(rows),128)
        self.assertEqual(min(int(r['min_distance']) for r in rows),3)
        self.assertTrue(all(r['correct']=='1' for r in read('resource')))
    def test_shared(self):
        # paired external process versus sensor change with shared fault
        for f,i,s,b,p in schedule(91827,3):
            if f=='stable' or p!='target_smart':continue
            w=world(f,s)
            u=w[:3]+('meter',)+w[4:]
            z=w[:3]+('world',)+w[4:]
            self.assertEqual(replay(u,'cycle_event',b,224,2,'shared'),replay(z,'cycle_event',b,224,2,'shared'))
if __name__=='__main__':unittest.main(verbosity=2)

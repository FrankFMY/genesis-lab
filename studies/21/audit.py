"""Independent Python reconstruction from published seeds, using paths of empirical tables."""
from common import read,HERE
import sys
MASK=(1<<64)-1
seeds=list(map(int,(HERE/'seeds.txt').read_text().split()))

class Stream:
    """Reference MT19937-64 stream matching the C++ standard engine."""
    def __init__(self,x):
        self.v=[x]
        for j in range(1,312):
            x=(6364136223846793005*(x^(x>>62))+j)&MASK
            self.v.append(x)
        self.at=0
    def __call__(self,n=None):
        a=self.v
        while True:
            i=self.at
            y=(a[i]&0xffffffff80000000)|(a[(i+1)%312]&0x7fffffff)
            x=a[(i+156)%312]^(y>>1)^(0xb5026f5aa96619e9 if y&1 else 0)
            a[i]=x;self.at=(i+1)%312
            x^=(x>>29)&0x5555555555555555
            x^=(x<<17)&0x71d67fffeda60000
            x^=(x<<37)&0xfff7eee000000000
            x^=x>>43
            if n is None:return x
            if x>=(1<<64)%n:return x%n

def life():
    g=Stream(seeds[0])
    env,act,judge=[Stream(g()) for _ in range(3)]
    signs=env()
    memory=[[None]*32 for _ in range(2)]
    indices=[0,0]
    before=after=attempts=0
    raw=read('life')
    assert len(raw)==10240
    for t,r in enumerate(raw):
        b=t//2048;first=int(b in (1,2,4))
        tries=0
        while True:
            h=act()
            if h>>32==0:continue
            tries+=1
            j=(h>>32)%5;i=h&1
            def entry(pos,fb):
                rec=memory[i][h>>pos&31]
                return (h>>fb)&7 if rec is None else rec[j]
            if entry(1,11)==entry(6,14):break
        assert t+1==int(r['t'])and i==int(r['side'])and tries==int(r['tries'])
        attempts+=tries
        u=env();coin=judge()
        for side in range(2):
            v=u>>(side*30);x=v&1
            rec=[]
            for j in range(5):
                d=v>>(1+3*j)
                c=(d if (j and side==first and b!=2) else d>>1)&1
                y=((signs>>(5*side+j))^x^d if j else d>>2)&1
                rec.append(x*4+c*2+y)
                if b!=2 and t%2048>=1024:
                    values=[row[j]%2 for row in memory[side] if row is not None
                            and (row[j]>>1)&1==c and (side!=i or row[j]>>2==x)]
                    score=2*sum(values)-len(values)
                    prediction=score>0 if score else coin>>(5*side+j)&1
                    if j:after+=prediction==y
                    else:before+=prediction==y
            if side==i:chosen=rec
        assert sum(a<<(3*k)for k,a in enumerate(chosen))==int(r['triples'])
        memory[i][indices[i]%32]=chosen;indices[i]+=1
    row=read('starts')[0]
    assert (int(row['now']),int(row['later']))==(before,after)
    print('Rebuilt every choice, memory write and open late score in life 0,',attempts,'proposals.')

def shuffle(g,n):
    v=list(range(n))
    for j in range(n):
        k=g(j+1);v[j],v[k]=v[k],v[j]
    return v
def unpack(v,d=3):return [v>>(2*k)&3 for k in range(d)]
def transform(t,x):
    a,p=t
    return [p[j][x[k]]for j,k in enumerate(a)]
def code(x,center):
    if not center:return x
    # Blockwise contrasts rather than constructing a 75 by 75 network.
    return [4*v-sum(x[j//4*4:j//4*4+4]) for j,v in enumerate(x)]

def propagate(vector,pairs,center):
    x=code(vector,center)
    y=[0]*(4*len(pairs[0][1]))
    for left,right in pairs:
        s=sum(x[4*i+k]for i,k in enumerate(left))
        for i,k in enumerate(right):y[4*i+k]+=s
    return code(y,center)

def natural(n=8):
    data=read('objects')
    for center,tag in [(False,'natural'),(True,'natural_c')]:
        master=Stream(seeds[22]);rules=Stream(seeds[31])
        rows=[r for r in data if r['mode']==tag]
        for idx in range(n):
            model,obs,info,act,test,meter=[Stream(master())for _ in range(6)]
            _,law,design,_=[Stream(rules())for _ in range(4)]
            stages=[(shuffle(model,3),[shuffle(model,4)for _ in range(3)])for _ in range(4)]
            model(2);topics=shuffle(model,3)
            memory=[]
            for layer in stages[:3]:
                p=[]
                for _ in range(64):
                    u=unpack(obs(64));p.append((u,transform(layer,u)))
                memory.append(p)
            picked=score=immediate=0
            for j in topics:
                v=[0]*12
                for _ in range(4):v[4*j+info(4)]+=1
                v=code(v,center)
                right=j
                for layer in (2,1,0):
                    right=stages[layer][0][right]
                    v=propagate(v,[(y,x)for x,y in memory[layer]],center)
                tied=[i//4 for i,r in enumerate(v)if r==max(v)]
                i=tied[act(len(tied))]
                picked+=i==right
                machines=[]
                for _ in range(3):
                    a=law(6);law(5)
                    machines.append((a,shuffle(law,4)))
                train=set()
                while len(train)<64:train.add(design(4096))
                immediate+=test(4)==meter(4)
                a,pi=machines[i]
                examples=[(f,[pi[f[a]]])for f in (unpack(z,6)for z in train)]
                # Backpropagate four readout basis vectors to the feature display.
                weights=[]
                for goal in range(4):
                    v=[0]*12;v[4*j+goal]=1
                    for pairs in reversed(memory):
                        v=propagate(v,[(y,x)for x,y in pairs],center)
                    weights.append(propagate(v[4*i:4*i+4],[(y,x)for x,y in examples],center))
                true_a,true_pi=machines[right]
                answer=[]
                for k in true_pi:
                    v=[k]*3
                    for stage in stages[:3]:v=transform(stage,v)
                    answer.append(v[j])
                for e in range(4096):
                    if e in train:continue
                    f=unpack(e,6)
                    ids=[4*r+k for r,k in enumerate(f)]
                    scores=[sum(w[k]for k in ids)for w in weights]
                    high=max(scores)
                    if scores[answer[f[true_a]]]==high:score+=12//scores.count(high)
            row=rows[idx]
            assert [picked,score,immediate]==[int(row[k])for k in ('pick','hit12','now')],(tag,idx,picked,score,row)
        print(tag,'checked',n,'worlds and',n*12096,'held-out predictions, comparing world totals via reverse propagation.')
if __name__=='__main__':
    if not __debug__:raise SystemExit('Run without -O')
    life();natural(512 if "--full" in sys.argv else 8)

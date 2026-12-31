"""Small independent checks using explicit functions and states."""
from itertools import permutations,combinations,product
from pathlib import Path
import csv, json,random
import numpy as np
from decode import valid,law,machine,decode,all3
from construct import plan
import forage
from contrast import tail,slope
from fractions import Fraction as R
def read(name):
    with open(name,newline="") as f:return list(csv.DictReader(f))
def update(g,x,w):
    for c in w:x^=(x^g[x])&(1<<(ord(c)-65))
    return x
def cycle(n,p):
    def go(x):
        y=0
        for i,j in zip(p,p[1:]+p[:1]):
            if x&~(1<<j)==1<<i:y|=1<<j
        return y
    w=[go(x) for x in range(1<<n)]
    assert valid(w)
    return w
def ringlaws(n):
    return [cycle(n,p) for k in range(3,n+1) for p in permutations(range(n),k) if p[0]==min(p)]
def tournament(F):
    return [sum(1<<i for i in range(len(F)) if (z:=(x&~(1<<i))) and z&~F[i]==0)
            for x in range(1<<len(F))]
def recursive(n):
    w=""
    for j in range(n):w+=chr(65+j)+w
    return w
def explicit_cycles():
    # Directly check switches, without state compression.
    g=ringlaws(4);assert len(g)==14
    for A,B in product(g,repeat=2):
        f=[(A,B)[x>>4][x%16]+16*int(bool(x%16)) for x in range(32)]
        assert valid(f)
    for A in g:
        for y in range(16):
            assert valid([16+(A[x%16] if x>=16 else y) for x in range(32)])
    return len(g)**2+16*len(g)
def certs(L):
    rows=read(f"checks{L}.csv")
    assert len(rows)==len(set(a["prefix"] for a in rows))
    count=0
    for a in rows:
        assert int(a["left"])==0
        if not int(a["through"]):continue
        g=tournament([int(a[f"F{i}"]) for i in range(5)])
        assert valid(g) and g[0]==0 and a["word"].startswith(a["prefix"])
        assert len(a["word"])==L and update(g,int(a["start"]),a["word"])==int(a["end"])!=0
        count+=1
    total=sum(int(a["through"]) for a in rows)
    first=sum(int(a["first24"]) for a in rows)
    assert total==sum(int(a["first500"]) for a in rows)
    assert f"P {total}\n" in Path(f"tree{L}.txt").read_text()
    return dict(blocks=len(rows),examples=count,through=total,first24=first)
def laws5():
    # Re-generate the family in Python and verify the criterion for every pair.
    pairs=list(combinations(range(5),2))
    F=np.zeros((3**10,5),np.uint8)
    for k,(i,j) in enumerate(pairs):
        z=np.arange(len(F))//3**k%3
        F[z==1,i]|=1<<j;F[z==2,j]|=1<<i
    g=np.zeros((len(F),32),np.uint8)
    for x in range(32):
        for i in range(5):
            z=x&~(1<<i)
            if z:g[:,x]|=((z&~F[:,i])==0).astype(np.uint8)<<i
    ok=np.ones(len(F),dtype=bool)
    for x in range(32):
        for y in range(x):ok&=(((x^y)&~(g[:,x]^g[:,y]))!=0)
    return F[ok],g[ok]
def simultaneous(G,w):
    x=np.broadcast_to(np.arange(32,dtype=np.uint8),(len(G),32)).copy()
    i=np.arange(len(G))[:,None]
    for ch in w:x^=(x^G[i,x])&(1<<(ord(ch)-65))
    return np.count_nonzero(x,axis=1)
def paths():
    F,G=laws5();assert len(G)==16764
    U=recursive(5)
    assert len(U)==31 and not simultaneous(G,U).any()
    weak="ABCDAEBCABDEACBAEDCBEACE"
    gs=ringlaws(5);assert len(gs)==74
    assert all(not update(g,1<<i,weak) for g in gs for i in range(5))
    k=int(np.flatnonzero(simultaneous(G,weak))[0]);s=next(x for x in range(32) if update(G[k],x,weak))
    # Enumerate deletions of one/two positions. Count positions, not distinct words.
    isreg=np.all(np.array([i.bit_count() for i in range(32)])[F]==2,axis=1)
    assert int(isreg.sum())==24
    regular=G[isreg]
    rows=[]
    for h in [1,2]:
        for ix in combinations(range(31),h):
            w=''.join(c for i,c in enumerate(U) if i not in ix)
            fail=simultaneous(regular,w)
            a=int(np.sum(fail!=0));b=''
            if not a:b=int(np.sum(simultaneous(G,w)!=0))
            rows.append(dict(length=len(w),removed=' '.join(str(i+1) for i in ix),word=w,
                             failures24=a,if_needed_failures16764=b))
    forage.save("deletions.csv",rows)
    return dict(U=U,weak=weak,F=F[k].tolist(),start=s,remaining=int(update(G[k],s,weak)),
                single_cut=sum(bool(r['failures24'] or r['if_needed_failures16764']) for r in rows[:31]),
                double_cut=sum(bool(r['failures24'] or r['if_needed_failures16764']) for r in rows[31:]))
def life():
    # Scalar replay paying costs before the reward, reading from the allocated records only.
    a,b,c=np.random.SeedSequence(forage.seed).spawn(3)
    w=forage.draw(4096,1,6,np.random.default_rng(b))
    def scalar(shift,corr):
        output=[]
        for i,x in enumerate(w["x"]):
            s=int(x)
            for t in range(int(w["d"][i])):
                s=int(w["records"][1][i//12,w["c"][t,i],(s+corr-shift)%8])
            output.append(int(w["marks"][i,s]))
        return np.array(output)
    for shift,corr in [(0,0),(1,0),(1,1)]:
        assert np.array_equal(scalar(shift,corr),forage.replay(w,777,shift,corr)['guess'])
    out={a['test']:a for a in read('outcomes.csv')}
    for price in [1,4]:
        for over in [12,14]:
            for p,name in ([(777,'main'),(0,'clue')] if price==1 else [(777,'frozen_x4'),(0,'expensive')]):
                alive=0
                for j in range(256):
                    E=72
                    for t in range(192*j,192*j+192):
                        if t%12==0 and p:E-=18*price
                        E-=over+(.5*int(w['d'][t])*price if p else 0)
                        if E<0:break
                        if p or w['hint'][t]==w['food'][t]:E+=20
                    else:alive+=1
                assert int(out[name]['survive'+str(over)])==alive
    assert tail(5)==R(107,12500) and slope(3,6)==(7,R(13,4))
    assert all(int(r['policy'])==(777 if int(r['price'])==1 else 0) for r in read("selections.csv"))
    assert [int(r['different']) for r in read('policies.csv')]==[0,49152]
def memory_limits():
    # Show that removing any query from the 36-query construction loses information.
    from memory import ranks
    w=plan(3)
    assert all(min(ranks(w[:k]+w[k+1:]))<8 for k in range(len(w)))
    # An irreversible machine can hide a signal after the first query.
    law0=(0,)*8
    for x in range(8):
        A=next(a for a in all3() if a[x]==0 and a!=law0)
        assert A[x]==law0[x] and any(A[y]!=law0[y] for y in range(8))
def main():
    report=dict(switches=explicit_cycles(),N27=certs(27),N28=certs(28),**paths())
    life();memory_limits()
    Path("audit.json").write_text(json.dumps(report,indent=2)+"\n")
    print(report)
if __name__=="__main__":main()

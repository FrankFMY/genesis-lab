"""Exploratory balanced projection family. No separate correctness or error signal."""
from itertools import product
from common import F, M, codes, save

HALF=F(1,2)


def mean2(ft,p,q):
    # p and q are the intervention probabilities of Y=1, given U=0,1.
    v=((1-p)*ft[0]+p*ft[1]+(1-q)*ft[2]+q*ft[3])/2
    return v*v


def average(pool,p,q):
    return sum(mean2(codes(f),p,q) for f in pool)/len(pool)


def neutral(ft):
    return ft[0]+ft[2]==ft[1]+ft[3]


def run():
    rows=[]
    for f in range(16):
        t=codes(f)
        a,b,c=[mean2(t,x,x) for x in (F(0),HALF,F(1))]
        d=mean2(t,F(0),F(1))-b
        assert (a==b==c)==neutral(t)
        rows.append(dict(table=f,code=''.join('+' if v==1 else '-'for v in t),
                       passive_zero=a,passive_fair=b,passive_one=c,
                       neutral=int(neutral(t)),perfect_gain=d))
    save('neutral_tables',rows)
    full=list(range(16))
    bipolar=[i for i in full if codes(i)[0]+codes(i)[2]==codes(i)[1]+codes(i)[3]==0]
    assert bipolar==[3,6,9,12]
    assert [r['table']for r in rows if r['neutral'] and r['perfect_gain']]==[6,9]
    out=[]
    for j in range(9):
        for k in range(9):
            p,q=F(j,8),F(k,8)
            a=average(bipolar,p,q)
            assert a==(q-p)**2/2
            for z in range(9):
                r=F(z,8)
                b=average(bipolar,r,r)
                w=F(M-1,8*M)
                raw=HALF+w*(average(full,p,q)-average(full,r,r))
                adjusted=HALF+w*(a-b)
                assert (adjusted>HALF)==(p!=q) and adjusted>=HALF
                out.append(dict(p0=p,p1=q,passive=r,raw=raw,paired=adjusted))
    save('repair',out)
    print('Binary grid:',len(out),'unequal rows:',sum(x['p0']!=x['p1'] for x in out))
    print('Raw signs', [sum((x['raw']>HALF)-(x['raw']<HALF)==s for x in out if x['p0']!=x['p1'])for s in [-1,0,1]])
    print('Paired signs',[sum((x['paired']>HALF)-(x['paired']<HALF)==s for x in out if x['p0']!=x['p1'])for s in [-1,0,1]])
    # Exhaustive check of the column-sum characterization up to five output labels.
    counts=[]
    for d in range(2,6):
        pop=0
        for f in product((-1,1),repeat=2*d):
            z=[f[i]+f[i+d] for i in range(d)]
            # Every deterministic passive output and every equal mixture.
            same=all((x+y)**2==4*z[0]**2 for x,y in product(z,repeat=2))
            assert same==(len(set(z))==1)
            pop+=same
        assert pop==2+2**d
        counts.append(dict(outputs=d,tables=4**d,neutral=pop,responsive=pop-4))
    save('repair_sizes',counts)


if __name__=='__main__':run()

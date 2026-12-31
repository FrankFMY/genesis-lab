"""One bit of internal state, arbitrary causal truth tables, all 8192 combinations."""
from model import *
import numpy as np
def compare(name,C):
    # table (state,q) for decision and (state,q,y) for the next memory
    n=len(C)
    Z=np.arange(8192,dtype=np.int32)
    f=Z>>9;g=(Z>>1)&255;m=Z&1
    # a full lap induces one of four functions on memory. After one lap, period divides 2.
    for z in C:
        q=z&1;y=z>>3&1
        m=g>>(4*m+2*q+y)&1
    start=m.copy()
    scores=np.zeros((2,len(Z)),dtype=np.int32)
    for i,z in enumerate(C+C):
        q=z&1;y=z>>3&1
        act=f>>(2*m+q)&1
        scores[0]+=act==y;scores[1]+=act==(C[(i+2)%n]>>3&1)
        m=g>>(4*m+2*q+y)&1
    assert np.array_equal(start,m)
    for j in [0,1]:
        a=scores[j];ref=a[(6<<9)+(102<<1)]  # q XOR m and q XOR y
        assert ref==2*sum((C[(i+1)%n]>>1&1)==(C[(i+2*j)%n]>>3&1) for i in range(n))
        best=int(a.argmax())
        yield dict(case=name,horizon=2*j,length=2*n,cell=int(ref),better=int((a>ref).sum()),equal=int((a==ref).sum()),best=int(a[best]),out=int(f[best]),update=int(g[best]),initial=best&1,mean=float(a.mean()))
if __name__=='__main__':
    write('machines.csv',(r for e in json.load(open(OUT/'detailed.json')) for r in compare(e['name'],e['cycle'])))

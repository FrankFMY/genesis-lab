from panel import curve
from shock import runs
import numpy as np
import pandas as pd
def scaled(m):
    # linear recurrence for aggregate moments (double), exponentiated to H
    h=2**(m+2)
    M=np.zeros((2*m+2,2*m+2))
    M[0,:m]=.5;M[0,m-1]+=.5
    for i in range(1,m):M[i,i-1]=.5
    B=M[:m,:m].copy();B[0,m-1]-=.5
    M[m:2*m,:m]=B;M[m:2*m,m:2*m]=B
    M[-1,m-1]=.5;M[-1,-1]=1.
    M[-2]=M[m:2*m].sum(0);M[-2,-2]=1.
    v=np.linalg.matrix_power(M,h)[:,0]
    assert abs(v[:m].sum()-1)<1e-5
    if m<=10:
        u,w=curve(runs(m),h)
        assert np.allclose([v[-1],v[-2]],[u[-1],w[-1]],rtol=1e-10)
    return (m,h,4*m,h//12,v[-1],v[-2]*2.56/h**2+.2*v[-1],1.28*(1+1/h))
if __name__=='__main__':
    df=pd.DataFrame([scaled(m) for m in range(6,25)],columns=['m','H','random_S','det_S_limit','queries','loss','no'])
    df.to_csv('scaling.csv',index=False,float_format='%.10f')
    print(df.round(7).to_string(index=False))

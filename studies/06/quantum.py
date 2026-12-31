"""Standard quantum theory. Two independent Bell pairs AB and CD, late joint basis on BC."""
from pathlib import Path
import numpy as np
import csv
I=np.eye(2);Z=np.diag([1.,-1.]);X=np.array([[0,1],[1,0.]])
def bell():
    return np.array([[1,0,0,1],[1,0,0,-1],[0,1,1,0],[0,1,-1,0]]).T/np.sqrt(2)
def experiment(u):
    initial=np.kron(bell()[:,0],bell()[:,0]).reshape(2,2,2,2)
    # contraction on the late BC modes. Columns carry unnormalised amplitudes for AD
    vectors=initial.transpose(0,3,1,2).reshape(4,4)@u.conj()
    total=vectors@vectors.conj().T
    dist=np.linalg.eigvalsh(total-np.eye(4)/4)
    cor=[]
    for v in vectors.T:
        amplitude=v/np.linalg.norm(v)
        z,x=(float((amplitude.conj()@np.kron(k,k)@amplitude).real) for k in (Z,X))
        prob=float(np.linalg.norm(v)**2)
        cor.append([prob,z,x])
    # Drawn A,D first via their local eigenbras; compare joint probability to projected AD prediction.
    h=np.array([[1.,1.],[1.,-1.]])/np.sqrt(2)
    for a,d in [(I,I),(I,h),(h,I),(h,h)]:
        prob1=abs(np.einsum('ai,dj,abcd,bck->ijk',a,d,initial,u.conj().reshape(2,2,4)))**2
        prob2=abs(np.kron(a,d).conj().T@vectors)**2
        assert np.allclose(prob1.reshape(4,4),prob2,atol=2e-14,rtol=0.)
    return float(np.sum(abs(dist))/2),np.array(cor)
def main():
    rng=np.random.default_rng(int(Path('qseed').read_text()))
    rows=[]
    for j in range(1002):
        if j==0:u=np.eye(4)
        elif j==1:u=bell()
        else:
            mat=rng.standard_normal((4,4))+1j*rng.standard_normal((4,4))
            q,r=np.linalg.qr(mat);z=np.diag(r);u=q*(z/np.abs(z))
        diff,c=experiment(u)
        assert np.allclose(c[:,0],.25,atol=1e-13,rtol=0.)
        assert diff<1e-13 and np.max(np.abs(c[:,0]@c[:,1:]))<1e-13
        rows.append([j,'product' if j==0 else 'Bell' if j==1 else 'random',format(diff,'.1e'),*[round(t,10) for t in c[:,1:].flatten()]])
    with open('quantum.csv','w',newline='') as f:
        out=csv.writer(f);out.writerow(['id','basis','trace_distance']+[k+str(j) for j in range(4) for k in ['ZZ','XX']]);out.writerows(rows)
    print(rows[:2],max(float(r[2]) for r in rows))
if __name__=='__main__':main()

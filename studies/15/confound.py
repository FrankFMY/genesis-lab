"""Observing a wire and operating it can lead to different conclusions."""
from common import *
from trials import arms,signals
def matrices(panel,ghost):
    n=len(panel);see=Counter();do=Counter()
    for u,w in product(range(n),range(2)):
        a=u
        see[a,panel[u if ghost else a][w]]+=1
        for a in range(n):do[a,panel[u if ghost else a][w]]+=1
    return see,do
def main():
    rows=[];exp=[]
    for m in (3,5,7,9):
        n=m*2
        for p in ([n],[m,m]):
            a=arms(p)
            h=matrices(a,False);z=matrices(a,True)
            assert h[0]==z[0]
            panel=[[y for y in range(n)if h[0][i,y]]for i in range(n)]
            choice=signals(panel,[0],4762177,4*n)[0]
            for i,y in product(range(n),repeat=2):
                assert h[1][i,y]==n*int(y in a[i])and z[1][i,y]==2
                rows.append(dict(m=m,parts=len(p),a=i,y=y,passiveReal=Fraction(h[0][i,y],2*n),passiveGhost=Fraction(z[0][i,y],2*n),doReal=Fraction(h[1][i,y],2*n),doGhost=Fraction(z[1][i,y],2*n),signal=choice))
        for t in range(7):
            score=1-Fraction(1,2*m**t)
            if m==3:
                # Chosen interventions cycle through buttons. Sum maximum likelihood over all outcomes.
                nout=sum(1 for seq in product(range(n),repeat=t) if all(y in a[j%n]for j,y in enumerate(seq)))
                assert nout==2**t and score==(1+Fraction(n**t-nout,n**t))/2
            exp.append(dict(m=m,h=t,accuracy=score))
    write('confound',rows);write('intervene',exp)
if __name__=='__main__':main()

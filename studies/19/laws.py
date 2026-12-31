"""Exact stationary calculations in relative coordinates plus deterministic changes."""
from itertools import product
from common import F,save

def sign(x):
    return int(x>0)-int(x<0)

def stats(h,e):
    k,z=1-2*h,1-2*e
    d=(4-3*k-k*z*z)/(20-15*k+3*k*z*z)
    p=(1+d)/2
    loss=(1-d)*(1-k*p*z*z/(1-k*(1-p)))/4
    gap=loss-d
    ident=(1-5*d)*(d*d+(1+h)*d-h)/((1+3*d)*(2-k+k*d))
    assert gap==ident
    return d,p,gap

def stationary(A):
    # Unknown row vector pi. The final row is its normalization.
    n=len(A)
    m=[[A[j][i]-int(i==j) for j in range(n)]+[F(0)] for i in range(n-1)]
    m.append([F(1)]*(n+1))
    for j in range(n):
        k=next(k for k in range(j,n) if m[k][j])
        m[k],m[j]=m[j],m[k]
        m[j]=[x/m[j][j] for x in m[j]]
        for k in range(n):
            if k!=j:m[k]=[x-m[k][j]*y for x,y in zip(m[k],m[j])]
    pi=[r[n]for r in m]
    assert sum(pi)==1 and min(pi)>=0
    assert all(sum(x*y for x,y in zip(pi,c))==u for c,u in zip(zip(*A),pi))
    return pi

def one(h,e,law,kind,a=F(0)):
    # q=0 aligned to P at start, 1 misaligned, 2 broad. Bit inversion symmetry.
    n=2 if kind in ('last','extra') else 3
    K=[[F(0)]*n for _ in range(n)]
    checks=[F(0)]*n
    correct=[F(0)]*n
    changes=[F(0)]*n
    for q in range(n):
        for live,b,l,r,flip,bonus in product(range(2),repeat=6):
            w=(e if b else 1-e)*(h if flip else 1-h)*(a if bonus else 1-a)/8
            if not w:continue
            s,t=((b,b) if live else (1-b,b) if law=='matched' else (l,1-l))
            test=q==2 or s==(q^int(kind=='mirror')) or bonus
            route=int(test and t==s)
            v=q
            if test:
                obs=r if kind=='coin' else t
                v=obs if n==2 or q in (2,obs) else 2
            checks[q]+=test*w
            correct[q]+=(route==live)*w
            changes[q]+=(v!=q)*w
            K[q][v if v==2 else (v^flip)]+=w
    pi=stationary(K)
    def mean(vals):return sum(i*v for i,v in zip(pi,vals))
    return mean(checks),mean(correct),pi[2] if n==3 else F(0),mean(changes)

def cases():
    for h,e in product(map(F,['0','1/128','1/32','1/16','1/8','1/4','1/2']),
                       map(F,['0','1/128','1/32','1/16','1/8','1/4','1/2'])):
        d,p,gap=stats(h,e)
        for law in ('matched','independent'):
            for kind in ['revision','last','coin','mirror']+(['extra'] if law=='matched' else []):
                rate,acc,wide,change=one(h,e,law,kind,d if kind=='extra' else F(0))
                if law=='matched':
                    if kind=='revision':assert (rate,acc,wide)==(p,1-d,d)
                    if kind=='mirror':assert rate==p and acc==(1+3*d)/2
                    if kind=='extra':assert rate==p and acc==1-d-gap
                    if kind=='coin':assert rate==F(3,5) and acc==F(4,5)
                yield dict(h=h,e=e,world=law,model=kind,check=rate,control=acc,
                           D=wide,update=change)
        for kind,rate,acc in [('old',F(1,2),F(3,4)),('no_update',F(1,2),F(3,4)),
                              ('always',1,1),('clock',(1+d)/2,(1+p)/2)]:
            # Balanced stationary P. The scheduled stop returns zero.
            yield dict(h=h,e=e,world='matched',model=kind,check=rate,control=acc,
                       D='-',update=0)

def steps():
    for scenario,tape in [('step','0'*4+'1'*12+'0'*12),('glitch','000010000'),
                          ('double','0000110000'),('spaced','00001010000')]:
        for model in ['revision','last','old','always']:
            mass=[F(1),F(0),F(0)] if model!='always' else [F(0),F(0),F(1)]
            for t,bit in enumerate(tape,1):
                b=int(bit)
                new=[F(0)]*3
                p=hit=F(0)
                for q,u in product(range(3),range(2)):
                    test=q in (2,u)
                    v=q
                    if test and model not in ('old','always'):
                        v=b if model=='last' or q in (2,b) else 2
                    p+=test*mass[q]/2
                    hit+=(test or u!=b)*mass[q]/2
                    new[v]+=mass[q]/2
                assert sum(new)==1
                yield dict(tape=scenario,model=model,t=t,B=b,check=p,control=hit,
                           after0=new[0],after1=new[1],afterD=new[2])
                mass=new
if __name__=='__main__':
    save('stationary',cases())
    save('steps',steps())

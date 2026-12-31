"""An external performance comparison. No budget or benefit signal reaches a circuit."""
from itertools import product
from common import F,save

def policies(tests):
    # A leaf names the chosen path. A node specifies a direction and two continuations.
    yield 0
    yield 1
    if tests:
        tails=list(policies(tests-1))
        yield from product([0,1],tails,tails)

def evaluate(policy,h,b):
    t=0
    while type(policy)!=int:
        d=policy[0]
        policy=policy[1+(b^(h*d))]
        t+=1
    return (t,int(policy==h))

def frontier(points):
    best={}
    for x,y in points:best[x]=max(best.get(x,0),y)
    out=[]
    for x,y in sorted(best.items()):
        if out and y<=out[-1][1]:continue
        while len(out)>1:
            a,b=out[-2];c,d=out[-1]
            if (d-b)*(x-c)>(y-d)*(c-a):break
            out.pop()
        out.append((x,y))
    return out

def budget():
    allpol=list(policies(2));assert len(allpol)==202
    worlds=[(0,0),(0,1),(1,0),(1,1)]
    tables=[[evaluate(p,h,b)for h,b in worlds]for p in allpol]
    rows=[]; cloud=[]
    for alpha in sorted({F(j,48)for j in range(25)}|{F(1,100),F(1,20),F(1,10)}):
        probs=[F(1,4),F(1,4),(1-alpha)/2,alpha/2]
        points=[]
        for i,col in enumerate(tables):
            cost=sum(v[0]*p for p,v in zip(probs,col))
            acc=sum(v[1]*p for p,v in zip(probs,col))
            points.append((cost,acc))
            if alpha in (0,F(1,6),F(1,2)):
                cloud.append(dict(alpha=alpha,index=i,tests=cost,control=acc))
        T=(7-2*alpha)/4
        A=1-alpha/2
        expected=[(0,F(1,2))]+([(T,A)] if alpha<F(1,6)else [])+([(2,F(1))] if alpha else [])
        assert (T,A) in points
        assert frontier(points)==expected,(alpha,frontier(points),expected)
        # The clock may randomise in advance, including sometimes asking nothing.
        fixed=[(c,a)for (c,a),tab in zip(points,tables)if len(set(k[0]for k in tab))==1]
        assert frontier(fixed)==[(0,F(1,2)),(2,1)]
        benchmark=F(1,2)+T/4
        rows.append(dict(alpha=alpha,early=2-T,tests=T,control=A,clock=benchmark,
                       excess=A-benchmark,best=max(A,benchmark),
                       error_given_early=2*alpha/(1+2*alpha),vertices=len(expected)))
    save('policies',cloud)
    save('budget',rows)
    print('All 202 relative trees at',len(rows),'leakage levels checked.')

def noisy():
    # Keep the original instructions unchanged. Flip each response independently.
    out=[]
    for a in (F(0),F(1,10),F(1,6),F(1,2)):
        for e in [F(0),F(1,100),F(1,20),F(1,10),F(1,4),F(1,2)]:
            control=cost=early_errors=total=0
            for h,b,d,x,z,n1,n2 in product([0,1],repeat=7):
                p=((a if b else 1-a)if h else F(1,2))/16
                p*=(e if n1 else 1-e)*(e if n2 else 1-e)
                total+=p
                u=x^d
                y=(u if h else x)^b^n1
                choice=y!=u
                if choice:
                    route=0
                    early_errors+=p*(route!=h)
                else:
                    v=z^(1-d)
                    y2=(v if h else z)^b^n2
                    route=(x^y)^(z^y2)
                cost+=p*(1 if choice else 2)
                control+=p*(route==h)
            assert total==1
            if e==0:assert (cost,control)==((7-2*a)/4,1-a/2)
            out.append(dict(alpha=a,noise=e,tests=cost,control=control,
                            wrong_among_early=early_errors/(2-cost)))
    save('noisy_stop',out)

if __name__=='__main__':budget();noisy()

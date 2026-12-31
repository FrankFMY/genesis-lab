from joint import *
from fractions import Fraction as F
def transitions(P,M,m,n,x):
    q,a,b=x
    l=move(q,a,m,P,M);r=move(q^3,b,n,P,M)
    return (l[0],l[1],b),(r[0]^3,a,r[1]),(q^l[3]^r[3],l[1],r[1])
def rest(P,M,m,n,x):
    q,a,b=x
    return (P[a][q]==P[b][q^3]==0 and M[a][0]==a and M[b][0]==b)
def graph(P,M,m,n,s):
    init=(s,4,4);pool=[init];links={};term=set()
    for x in pool:
        a,b,c=transitions(P,M,m,n,x)
        if rest(P,M,m,n,x):term.add(x)
        links[x]=[a,b]
        for y in [a,b]:
            if y not in pool:pool.append(y)
    reach=set(term)
    while True:
        old=len(reach)
        reach|={x for x in pool if any(y in reach for y in links[x])}
        if len(reach)==old:break
    return pool,links,term,reach
def solve(P,M,m,n,s,p):
    pool,links,term,reach=graph(P,M,m,n,s)
    transient=[x for x in pool if x in reach-term]
    tabs,sett=bind(P,M)
    def end(x):
        q,a,b=x
        if x not in term:return [0,0,0]
        if sett[m][1][a]!=4*a+q or sett[n][1][b]!=4*b+(3^q):return [0,0,1]
        return [int(q==1),int(q==2),int(q not in(1,2))]
    N=len(transient);rows=[]
    for i,x in enumerate(transient):
        line=[F(int(i==j)) for j in range(N)]+[F(0)]*3+[F(1)]
        for y,u in zip(links[x],[p,1-p]):
            if y in transient:line[transient.index(y)]-=u
            else:
                for k,v in enumerate(end(y)):line[N+k]+=u*v
        rows.append(line)
    for i in range(N):
        assert rows[i][i];rows[i]=[v/rows[i][i]for v in rows[i]]
        for k,r in enumerate(rows):
            if k!=i and r[i]:rows[k]=[x-r[i]*y for x,y in zip(r,rows[i])]
    v=rows[0][N:] if N else [*end(pool[0]),0]
    return dict(p=str(p),reachable=len(pool),quiet=len(term),dead=len(pool)-len(reach),X=str(v[0]),Y=str(v[1]),unknown=str(v[2]),never=str(1-sum(v[:3])),time_to_class=str(v[3]))
def main():
    w=load('example_pair.json');P,M=w['P'],w['M'];m,n,s=w['m'],w['n'],w['q']
    print(w['ix'],m,n,s)
    out=[solve(P,M,m,n,s,p)for p in (F(1,10),F(1,4),F(1,2),F(3,4),F(9,10))]
    write('timing.csv',out);print(out)
    x0=(s,4,4);scenarios2=[]
    for preset in ('AB','BA','together','ABhold','ABswap'):
        x=x0;path=[]
        while x not in path:
            path.append(x)
            if rest(P,M,m,n,x):break
            def take(t,i):return transitions(P,M,m,n,t)[i]
            if preset=='BA':x=take(take(x,1),0)
            elif preset=='together':x=take(x,2)
            else:
                x=take(take(x,0),1)
                if preset=='ABhold':x=x[0],x[1],1
                if preset=='ABswap' and len(path)==2:x=x[0],x[1],3
        scenarios2.append(dict(key=preset,rest=int(rest(P,M,m,n,x)),length=len(path),period=0 if rest(P,M,m,n,x) else len(path)-path.index(x),path=path))
    save('orders.json',scenarios2);print(scenarios2)
    other=[]
    for ix,r in enumerate(sample()):
        v=bind(table(r['P'],3,4,5),table(r['M'],5,5,5))
        for sync in (0,1):
            for m,n,s in scenarios():
                a=trace(v,m,n,s,sync)[0];other.append(dict(ix=ix,sync=sync,m=m,n=n,s=s,conflict=a[0],ok=a[1],switch=a[3],strict=a[4]))
    write('extra.csv',other)
    for sync in [0,1]:
        t=[r for r in other if r['sync']==sync and r['conflict']]
        print(len(t),sum(r['ok']for r in t),sum(bool(r['strict'])for r in t))
if __name__=='__main__':main()

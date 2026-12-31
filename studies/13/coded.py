"""Finite two-token dynamics. No score, law adaptation, stop or desired state is evaluated here."""
def move(q,h,m,P,M,override=None,observe=None):
    a=P[h][q] if override is None else override
    e=(3-a if m else a) if a else 0
    code=2*(a-1)+(e if observe is None else observe) if a else 0
    return q^e,M[h][code],a,e
def flip(q):return [0,2,1,3][q]
def reflect(h):return h^1 if h!=4 else 4
def route(a,m):return 3-a if m else a
def digits(x,b,n):return [(x//(b**i))%b for i in range(n)]
def number(P,b):return sum(u*b**i for i,u in enumerate(sum(P,[])))
def table(x,b,width,h):return [digits(x//(b**(width*k)),b,width)for k in range(h)]

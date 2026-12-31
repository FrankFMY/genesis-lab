from hazard import *
import math
def main():
    out=[];lim=[]
    for name,x in targets.items():
        s=x&63
        def fail(tape):
            m=0
            for i in range(6):
                w=s^1<<i
                for z in tape:
                    w=int(F[w+64*z])&63
                    if w==s:break
                else:m+=1<<i
            return m
        masks=[]
        for tape in product(options(x),repeat=4):
            m=fail(tape);masks.append(m)
            out.append(dict(goal=name,z1=tape[0],z2=tape[1],z3=tape[2],z4=tape[3],count=m.bit_count(),mask=m))
        c=min(m.bit_count() for m in masks)/6
        for p in [.01,.05,.1,.25]:
            T=256
            def bound(L):return (1-c*(L-7)*p*(1-p)**(L-1))**(T//L)
            L=min(range(8,T+1),key=bound)
            # Lower bound from the event that successive shocks are separated by at least 3.
            low=sum(math.comb(T-2*(k-1),k)*p**k*(1-p)**(T-k) for k in range((T+2)//3+1))
            lim.append(dict(goal=name,p=p,minfrac=c,block16=bound(16),best_block=L,upper=bound(L),lower_spacing=low,lower_union=max(0,1-(2*T-3)*p*p)))
    write('tapes.csv',out);write('bounds.csv',lim)
if __name__=='__main__':main()

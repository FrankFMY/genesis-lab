"""Exact finite-horizon law. Integer counts, a FIFO per tag and no fitted parameters."""
from collections import Counter, defaultdict
from functools import lru_cache
from common import F, M, T, collision, codes, materialized, ratio, save


def flow(m, before, after, fixed=False, gain=1, n=T):
    # Each tuple contains equally likely outcomes, with multiplicity.
    # Empty tuples have zero response. Observations are stored in chronological order.
    scale = 8*m*m
    k = len(before[0])
    assert all(len(q)==k for q in (*before,*after))

    @lru_cache(None)
    def mass(memory):
        return sum(memory)**2 if fixed else collision(memory)

    live=set(before[0])
    def canonical(q):
        if fixed:
            return q
        # The live pair and its complement are both invariant classes.
        # Within each class any permutation preserves both phase laws.
        renaming={}
        option={True:iter(sorted(live)),False:iter(sorted(set(before[1])-live))}
        for v in q:
            if v not in renaming:renaming[v]=next(option[v in live])
        return tuple(renaming[i] for i in q)

    @lru_cache(None)
    def shifts(memory, law):
        return Counter(canonical((memory+(v,))[-m:]) for v in law).items()

    pop = {((),()):1}
    den = 1
    curve = []
    for t in range(2*n+1):
        a,b = before if t<n else after
        out = defaultdict(int)
        total_a = 0
        assert sum(pop.values()) == den
        for (u,v),multiplicity in pop.items():
            w = scale//2 + gain*(mass(u)-mass(v))
            wa = w*multiplicity
            wb = (scale-w)*multiplicity
            total_a += wa
            if t==2*n:
                continue
            for nxt,count in shifts(u,a):
                out[nxt,v] += wa*count
            for nxt,count in shifts(v,b):
                out[u,nxt] += wb*count
        curve.append(F(total_a,den*scale))
        pop = out
        den *= scale*k
    return curve


def run():
    results=[]
    exact=[]
    table_rows=[]
    def record(label,curve):
        for t,p in enumerate(curve):
            s = p if t<T else 1-p
            results.append(dict(mechanism=label,prior_visits=t,trial=t+1,
                                self_tag="A" if t<T else "B",p_A=ratio(p.numerator,p.denominator),
                                p_self=ratio(s.numerator,s.denominator)))
            if t in (0,1,2,4,8,16,31,32,33,36,40,48,64):
                exact.append(dict(mechanism=label,prior_visits=t,p_A=p,p_self=s))
    before = materialized(None)
    for label,sign in [('fresh',1),('opposed',-1),('cut',0)]:
        curve=flow(M,before,before[::-1],gain=sign)
        record(label,curve)
        if label=='fresh':
            assert curve[0]==curve[1]==F(1,2)
            # If the first two tags coincide their two traces can already repeat.
            assert curve[2]==F(1,2)+F(1,2)*(F(1,2)+F(1,8*M*M))*F(1,8*M*M)*2*(F(1,2)-F(1,4))
            assert curve[T]>F(1,2) and curve[-1]<F(1,2)
    for g in (0,1):
        mean=[F(0)]*(2*T+1)
        for f in range(16):
            ab=materialized(f,g)
            curve=flow(M,ab,ab[::-1],fixed=True)
            signed=codes(f)
            p=F(1,2)+F(M-1,8*M)*(F(signed[g]+signed[3^g],2)**2-F(sum(signed),4)**2)
            table_rows.append(dict(table=f,code=''.join('+' if i>0 else '-' for i in signed),
                              inverted=g,balanced=p,trained=curve[T],recovered=1-curve[-1]))
            mean=[a+b/16 for a,b in zip(mean,curve)]
        record('frozen_mean_'+str(g),mean)
    save('free',results)
    save('free_exact',exact)
    save('frozen',table_rows)
    print('Exact trajectories. Trial 33 gives P(A) for the old role. Trial 65 gives P(B) after the change.')
    for row in results:
        if row['prior_visits'] in (T,2*T):
            print(row['mechanism'],row['trial'],row['p_A'] if row['trial']==T+1 else row['p_self'])


if __name__ == '__main__':
    run()

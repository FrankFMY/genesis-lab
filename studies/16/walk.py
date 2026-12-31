"""Exploratory gate-free walk. All conductances and laws below are exact."""
import csv
from fractions import Fraction as F
from certificate import parts
from classify import save


def weight(p,z):
    return sum(F(m,m+z) for m in p)


def hit(a,b,z):
    x,y=weight(a,z),weight(b,z)
    return x/(x+y)


def extremes(q,d):
    k,r=divmod(q,d)
    return (q-d+1,)+(1,)*(d-1), (k+1,)*r+(k,)*(d-r)


def main():
    rows=[]
    for q in range(2,65):
        # It suffices to check adjacent cardinalities for a strict total ordering.
        for label,z in [("unit",F(1)), ("4/q",F(4,q))]:
            pairs=[(extremes(q,d)[0],extremes(q,d-1)[1]) for d in range(2,q+1)]
            if q<=17:
                groups={}
                for p in parts(q):
                    groups.setdefault(len(p),[]).append(weight(p,z))
                for d,vals in groups.items():
                    assert tuple(weight(p,z) for p in extremes(q,d))==(min(vals),max(vals))
            vals=[hit(a,b,z) for a,b in pairs]
            if z==F(4,q):
                assert min(vals)>F(1,2)
            else:
                assert (min(vals)>F(1,2))==(q<10)
                assert (min(vals)<F(1,2))==(q>10)
            a,b=pairs[vals.index(min(vals))]
            rows.append(dict(q=q,scale=label,z=z,
                             dA=len(a),dB=len(b),minimum=min(vals),mean_steps=4*q/(z*(weight(a,z)+weight(b,z)))))
    save('walk_bounds',rows)
    tests=[]
    with open('results/matched.csv') as f:
        for r in csv.DictReader(f):
            tests.append((f"matched_{r['q']}",*[tuple(map(int,r[k].split()))for k in 'AB']))
    tests += [('tie_10',(5,)+(1,)*5,(2,)*5),('failure_11',(7,1,1,1,1),(3,3,3,2)),
              ('same_parity_17',(10,)+(1,)*7,(3,3,3,3,3,2)),('equal_d',(2,2),(3,1)),
              ('equal_d_parity',(4,4),(6,2)),('sharp_22',(11,)+(1,)*11,(2,)*11)]
    out=[]
    for name,a,b in tests:
        q=sum(a)
        assert q==sum(b)
        for z in dict.fromkeys([F(1),F(4,q),F(6,q),F(1,1000)]):
            x,y=weight(a,z),weight(b,z)
            out.append(dict(case=name,q=q,A=' '.join(map(str,a)),B=' '.join(map(str,b)),dA=len(a),dB=len(b),
                            z=z,wA=x,wB=y,hitA=x/(x+y),mean_steps=4*q/(z*(x+y))))
    save('walk',out)


if __name__=='__main__':
    main()

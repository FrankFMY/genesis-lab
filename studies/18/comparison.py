"""Probe timing, readout interventions, elementary transfer and noisy boundaries."""
from common import F, save
from math import comb
from itertools import product

def old():
    # Until the first opposite command every response at the selected bank
    # is the same. Relative response r is stored with silent padding.
    rows=[]
    for name,g in [('tied',1),('independent',0),('opposed',-1),('alternate',None)]:
        tail=F(1)
        for t in range(1,33):
            p=F(0) if g is None else F(1,2)+g*F(min(t,4)**2,128)
            rows.append(dict(feedback=name,tested=t,unidentified=tail,repeat=p,
                             next_identifies=1-p))
            tail*=p
    save('timing',rows)

def decision(rows,clock=False,colour_blind=False):
    if clock:
        if len(rows)>=2:return ('park',rows[0][2]^rows[1][2])
        return (0,len(rows))
    old={}
    for c,d,r in rows:
        if colour_blind:c=0
        if (c,d^1) in old:return ('park',old[c,d^1]^r)
        old[c,d]=r
    if not old:return (0,0)
    c,d=min(old)
    return (c,d^1)

def transfer():
    # Equal weight for each ordered pair of forced colours and directions
    # and each world. Response bits are physical consequences.
    rows=[]
    for n in [1,2,3,4,8]:
        for label in ('clock','ignore_colour','reference'):
            trials=halt=early=correct=targets=unresolved=known=route_ok=0
            for b in product((0,1),repeat=n):
                for h,c,j,d,l in product(range(2),range(n),range(n),range(2),range(2)):
                    tests=[(c,d,b[c]^(d*h)),(j,l,b[j]^(l*h))]
                    act=decision(tests,label=='clock',label=='ignore_colour')
                    solved=c==j and d!=l
                    trials+=1;known+=solved;unresolved+=not solved
                    halt+=act[0]=='park'
                    early+=not solved and act[0]=='park'
                    route_ok+=solved and act==('park',h)
                    targets+=not solved and any(act==(a,u^1) for a,u,_ in tests)
            assert known*2*n==trials and route_ok==known
            rows.append(dict(colours=n,policy=label,cases=trials,known=known,
                       correct_known=route_ok,unresolved=unresolved,early=early,good_next=targets,
                       early_all=F(early,trials),right_next_all=F(targets+route_ok,trials)))
    save('transfer',rows)

def twins():
    # In the bypass world the motor directly receives the upstream intention
    # (or X) exactly as before, but the outgoing U wire is disconnected.
    rows=[]
    for bypass,cut,invert in product(range(2),repeat=3):
        wins=total=evidence=matched=changes=0
        for h,b,x,z,v,w in product(range(2),repeat=6):
            def y(x,d,u):
                source=(x^d if bypass else u) if h else x
                return source^b
            r=x^y(x,0,x)
            s=z^y(z,1,z^1)
            assert r==b and s==h^b
            gate=r^s
            estimate=0 if cut else gate
            true=h if not bypass else 0
            evidence+=gate==h
            matched+=estimate==true
            changes+=y(x,0,x)!=y(x,0,x^1)
            path=h^invert
            def output(private):return private if estimate==path else w
            wins+=output(v)!=output(v^1)
            total+=1
        rows.append(dict(bypass=bypass,cut=cut,remap=invert,world_runs=total,
                 evidence=F(evidence,total),wire_influence=F(changes,total),
                 report_matches_wire=F(matched,total),future_control=F(wins,total)))
    save('twins',rows)

def noise():
    # Repeated disjoint pairs, with independent flips on each response.
    rows=[]
    for e in [F(0),F(1,100),F(1,20),F(1,10),F(1,4),F(1,2)]:
        q=2*e*(1-e)
        for k in (1,3,5,9,15,31):
            fail=sum(comb(k,i)*q**i*(1-q)**(k-i)for i in range(k//2+1,k+1))
            # Separate designed reference. Pool signs in each direction first.
            s=sum(comb(k,i)*e**i*(1-e)**(k-i)for i in range(k//2+1,k+1))
            rows.append(dict(flip=e,pairs=k,single_error=q,
                           success_vote=1-fail,success_pool=1-2*s*(1-s)))
    save('noise',rows)

def main():
    old();transfer();twins();noise()
    print('Timing, forced histories, bypass and noise tables built.')

if __name__=='__main__':main()

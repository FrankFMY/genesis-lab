"""Observational twins, independent probes and implementation provenance."""
from genesis import graph,trial,save
from observer import explore
from itertools import product
from math import lcm
import random

def alias(n,p,q,mode='arithmetic',colors=None):
    """Two marker channels queried together. No reset. Return estimates and transcript."""
    # second comparison (when enabled) uses one extra bit: same natural color as home
    if mode=='tables':
        g=graph(tuple(range(1,n))+(0,),tuple((i-1)%n for i in range(n)))
    pos=0
    obs=explore(32,1,True)
    op=next(obs)
    transcript=bytearray()
    while True:
        reply=0
        if op==4:
            home=pos
        elif op==5:
            reply=int((pos-home)%p==0 and (pos-home)%q==0 and
                      (colors is None or colors[pos]==colors[home]))
        elif mode=='tables':
            pos=g[pos][op]
        else:
            pos=(pos+(1,-1,-1,1)[op])%n
        transcript.append(op*2+reply)
        try:
            op=obs.send(reply)
        except StopIteration as stop:
            return len(stop.value or ()),transcript

def run():
    rows=[['n','p','q','inferred','expected','steps','same_as_quotient','same_as_table']]
    for n in range(2,33):
        div=[d for d in range(1,n+1) if n%d==0]
        for p,q in product(div,repeat=2):
            k=lcm(p,q)
            est,t=alias(n,p,q)
            eq=t==alias(k,k,k)[1]
            alt=t==alias(n,p,q,'tables')[1]
            assert eq and alt and est==k
            rows.append([n,p,q,est,k,len(t),eq,alt])
    save('periods',rows)
    print('periods',len(rows)-1)
    # Biomarker: compare complete natural-color sequences over two successive periods.
    # Enumerate binary colorings with fixed origin, A moves only; no color model in explore.
    rows=[['small_period','assignments','no_discrepancy','predicted','recovered_by_single_site']]
    for m in range(2,11):
        same=single=0
        for c in range(1<<(2*m)):
            same+=(c&((1<<m)-1))==c>>m
            single+=(c&1)!=(c>>m&1)
        assert same==1<<m
        rows.append([m,1<<(2*m),same,1<<m,single])
    save('second_sensor',rows)
    # Seeded challenge/response. Agent knows the test, not the stimulus generator.
    # For each hidden channel, native and wrapped implementations return identical bits.
    rows=[['seed','coupled','implementation','matches','reject_null']]
    for i in range(1000):
        for coupled in [0,1]:
            for typ in ['internal','wrapper']:
                r=random.Random(i+21000)
                s=random.Random(i+91000)
                score=0
                for _ in range(64):
                    challenge=r.getrandbits(1)
                    coin=s.random()
                    if typ=='internal':
                        response=challenge ^ int(coin >= (0.85 if coupled else .5))
                    else:
                        response=(challenge if coin<(.85 if coupled else .5) else 1-challenge)
                    score+=int(response==challenge)
                rows.append([i,coupled,typ,score,int(score>=45)])
            assert rows[-1][-2:]==rows[-2][-2:]
    save('challenge',rows)
    print('challenge',[sum(x[-1] for x in rows[1:] if x[1]==v and x[2]=='internal') for v in [0,1]])
if __name__=='__main__':
    run()

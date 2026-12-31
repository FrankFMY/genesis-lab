"""All placements of one defect chosen independently of experiments."""
from continuous import packed,cycle,save,root
import random,statistics
def run():
    rng=random.Random(root+703)
    rows=[['d','i','schedule','steps','known_D','observed_both_contexts','detected_defects','possible_defects']]
    for d in (6,10,14):
        n=1<<d
        for i in range(60):
            a=cycle(d,rng)
            schedules={'repeat':a[:n]*2+a[:d],
                       'random':tuple(rng.randrange(2) for _ in range(2*n+d)),
                       'longer':cycle(d+1,rng)}
            for name,w in schedules.items():
                assert len(w)==2*n+d
                observed=set(packed(w,d+1))
                both=sum(x in observed and x+n in observed for x in range(n))
                # One of the 2n contexts flips output. A D-model is impossible
                # iff the twin context occurred too. Count all placements analytically.
                assert name!='longer' or both==n
                assert name!='repeat' or both==0
                rows.append([d,i,name,len(w),len({x%n for x in observed}),both,2*both,2*n])
    save('defects',rows)
    for d in [6,10,14]:
        print(d,statistics.mean(r[6]/r[7] for r in rows[1:] if r[0]==d and r[2]=='random'))
if __name__=='__main__':run()

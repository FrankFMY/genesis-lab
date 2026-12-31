"""One set of identical archives produced in three different ways."""
import itertools,csv
from pathlib import Path
from collections import Counter
D=range(4)
def compatible(x,a):return (2*x+a)%4==x
def gen(model,forced):
    for x,a in itertools.product(D,repeat=2):
        if model=='constraint':
            # x is a dummy seed. Two steps solve the constraint for any choice.
            y=(2*x+a)%4
            yield (2*y+a)%4,a,True
        if model=='common_past':
            yield x,(a if forced else (-x)%4),True
        if model=='selection':
            yield x,a,compatible(x,a)
rows=[]
for forced in [False,True]:
    for model in ['constraint','common_past','selection']:
        cnt=Counter((x,a) for x,a,ok in gen(model,forced) if ok)
        accepted=sum(cnt.values())
        for x,a in itertools.product(D,repeat=2):
            rows.append(dict(forced=int(forced),model=model,x=x,a=a,
                             kept=accepted,total=16,conditional=cnt[x,a]/accepted))
        rate=sum(v for (x,a),v in cnt.items() if compatible(x,a))/accepted
        assert rate==(.25 if model=='common_past' and forced else 1)
        assert accepted==(4 if model=='selection' else 16)
        if not forced:
            assert all(cnt[x,a]/accepted==(.25 if compatible(x,a) else 0)
                       for x,a in itertools.product(D,repeat=2))
        print(model,'forced',forced,'retention',accepted/16,'match',rate)
with (Path(__file__).parent/'results/bridge.csv').open('w',newline='') as fp:
    w=csv.DictWriter(fp,fieldnames=rows[0],lineterminator='\n');w.writeheader();w.writerows(rows)

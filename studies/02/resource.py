"""One irreversible intervention. Read the stock without consuming it."""
from maplab import maps, travel, BASE,save,reach
from collections import Counter
import json

def stock(g,h,words,mode):
    # Initially every physical site has one unit. Deplete the home reserve only.
    reserve={(u,b):1 for u in range(3) for b in [0,1]}
    reserve[0,0]=0
    if mode=='copied':reserve[0,1]=0
    def read(w):
        layer=travel(g,h,w)
        return reserve[0,layer]
    assert read([])==0
    obs=[]
    for q in BASE:
        w=words[q]
        if mode=='refill':reserve[0,0]=1
        obs.append(read(w))
        if read(w+[-e for e in reversed(w)])!=0:return 'refuse'
    return 'six' if any(obs) else 'three'

def run():
    plans=json.load(open('shortest_trees.json'))
    rows=[['map','flips','reachable','mode','answer']]
    total=Counter()
    for i,(g,l) in enumerate(maps()):
        for h in range(64):
            n=reach(g,h)
            for mode in ['local','copied','refill']:
                decision=stock(g,h,plans[str(i)]['words'],mode)
                rows.append([i,h,n,mode,decision])
                total[mode,n,decision]+=1
                assert decision==('refuse' if mode=='refill' else 'three' if mode=='copied' or n==3 else 'six')
    save('resource',rows)
    print(total)
if __name__=='__main__':run()

"""Fault domains, not read counts. One arbitrary device, <=1 lie per other device."""
from maplab import maps,travel,parity,save,BASE,play
import json
from itertools import product
def perform(tree,s,fault):
    key='65535/0/6'
    queries=[]
    while tree[key][0]:
        q,z,o=tree[key]
        key=(z,o)[parity(q&s)^(fault==len(queries))]
        queries.append(q)
    return tree[key][1],queries

def run():
    with open('shortest_trees.json') as f:plans=json.load(f)
    rows=[['map','s','fault_A','fault_B','fault_C','defective','bad_answer','read_upper','travel_upper','correct']]
    for mid,plan in plans.items():
        words=plan['words']
        # A bad instrument can force either final decision. Exhaust both.
        for s in range(16):
            expected=int(bool(s))
            singles={}
            for e in range(-1,6):
                result,qs=perform(plan['tree'],s,e)
                assert result==expected
                singles[e]=(result,len(qs),2*sum(len(words[q]) for q in qs))
            worst=max(2*sum(len(words[q]) for q in perform(plan['tree'],j,e)[1])
                      for j in range(16) for e in range(-1,6))
            for bad,e,f,b in product(range(3),range(-1,6),range(-1,6),[0,1]):
                votes=[singles[e],singles[f]]
                votes.insert(bad,(b,6,worst))
                used=votes[:2] if votes[0][0]==votes[1][0] else votes
                ok=int(sum(v[0] for v in used)>len(used)/2)==expected
                assert ok
                pattern=[e,f]
                pattern.insert(bad,'bad')
                rows.append([mid,s,*pattern,bad,b,sum(v[1] for v in used),sum(v[2] for v in used),ok])
    save('redundancy',rows)
    print('robust',len(rows)-1,max(v[7] for v in rows[1:]),max(v[8] for v in rows[1:]))
if __name__=='__main__':run()

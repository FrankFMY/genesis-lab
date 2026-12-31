"""Access to future options. A pair of three-button panels, with a possibly stale map.
Rather than assigning a value to breadth, route simultaneous raw clock pulses.
The real switchboard is inspected only outside the comparison."""
from basics import *
PANELS={'L':('ABC','DDD'),'R':('AAA','BCD'),'equal':('AAA','DDD')}
def read_panel(labels,visible,r):
    x=labels
    for _ in range(5):
        arrivals=[{a for a in bank if not x[ord(a)-65]}for bank in PANELS[visible]]
        if any(arrivals):
            if all(arrivals):return '=',set()
            return ('L' if arrivals[0]else 'R'),set.union(*arrivals)
        x=tuple(r[i]for i in x)
    raise AssertionError
def enter(labels,visible,actual,r):
    # Commit to a branch. Only now are the real downstream buttons exposed.
    side,_=read_panel(labels,visible,r)
    return side,tuple() if side=='=' else tuple(sorted(set(PANELS[actual][side=='R'])))
def main():
    r=load('timer')['r']
    counts=defaultdict(Counter)
    for x in read('timerStates'):
        labels=decode(x['labels']);weight=int(x['weight']);times=decode(x['times'])
        raw={v:read_panel(labels,v,r)for v in PANELS}
        groups=['all']
        if len(set(labels))==4:groups+=['strict']
        if times.count(min(times))==1:groups+=['uniqueFirst']
        for v,(choice,ids) in raw.items():
            t={chr(65+i):d for i,d in enumerate(times)}
            # Independent verification using delays, not the online gate logic.
            start=[min(t[i] for i in bank) for bank in PANELS[v]]
            assert choice==('L' if start[0]<start[1] else 'R' if start[1]<start[0] else '=')
            if choice!='=':
                b=PANELS[v][choice=='R']
                assert ids=={i for i in b if t[i]==min(start)}
            if v!='equal'and 'uniqueFirst'in groups:
                assert raw['L'][1]==raw['R'][1] and len(ids)==1
            for actual in (('L','R')if v!='equal' else ('equal',)):
                for tag in groups:
                    c=counts[tag,v,actual]
                    c['total']+=weight
                    for a,b in [('left','L'),('right','R'),('tie','=')]:c[a]+=weight*(choice==b)
                    if actual!='equal':
                        wide=max(range(2),key=lambda j:len(set(PANELS[actual][j])))
                        c['wide']+=weight*(choice=='LR'[wide])
                        c['changedVisible']+=weight*({raw['L'][0],raw['R'][0]}=={'L','R'})
                        a0=enter(labels,v,'L',r)
                        a1=enter(labels,v,'R',r)
                        c['changedRealOnly']+=weight*(a0[0]!=a1[0])
                        c['accessChanged']+=weight*(a0[1]!=a1[1])
                        c['fastLost']+=weight*bool(ids and not ids.intersection(enter(labels,v,actual,r)[1]))
    rows=[]
    for (tag,v,a),c in counts.items():
        assert c['total']==c['left']+c['right']+c['tie']
        if tag=='strict':
            assert c['total']==2404224 and c['tie']==0
            if v!='equal':
                assert 4*c['wide']==(1+2*(v==a))*c['total']
                assert c['changedVisible']*2==c['total']
                assert c['changedRealOnly']==0 and c['accessChanged']==c['total']
                assert c['fastLost']*2==(v!=a)*c['total']
            else:assert c['left']==c['right']
        key=['total','left','right','tie','wide','changedVisible','changedRealOnly','accessChanged','fastLost']
        row=dict(sample=tag,visible=v,actual=a,**{k:c.get(k,'')for k in key})
        rows.append(row)
    write('options',rows)
if __name__=='__main__':main()

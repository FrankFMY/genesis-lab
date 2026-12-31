"""Replay each retained life literally. Never imports the direct simulator."""
from common import read,save, F
from itertools import product,groupby

def test(codes):
    # Derive admissible commands from still possible worlds. Include both starting
    # directions and forced same-direction replays. Only the recorded frozen entries count.
    worlds={(0,0),(0,1),(1,0)}
    todo=[(0,frozenset(worlds))]
    seen=set()
    while todo:
        state,remaining=todo.pop()
        if (state,remaining) in seen:continue
        seen.add((state,remaining))
        active={h for h,b in remaining}
        assert state in codes
        current=codes[state]
        if len(active)==1:
            assert current==4+next(iter(active))
            continue
        assert current<4
        for direction in (0,1):
            for r in (0,1):
                consistent=frozenset((h,b) for h,b in remaining if
                                     (b^(direction if h else 0))==r)
                if not consistent: continue
                if state!=0 and direction==current//2:
                    assert len({h for h,b in consistent})==1
                cells=[state%3,state//3]
                cells[direction]=1+r
                todo.append((cells[0]+3*cells[1],consistent))
    assert len(seen)==8
    # Test the freely chosen path under every external cue sequence and both private inputs.
    total=cost=wins=0
    for (h,b),x,z,v,external in product(sorted(worlds),range(2),range(2),range(2),range(2)):
        q=0
        for t in range(3):
            a=codes[q]
            if a>=4:break
            assert t<2
            cue=(x,z)[t]
            u=cue^(a//2)
            y=(u if h else cue)^b
            q+=(1+(cue^y))*(1 if u==cue else 3)
        assert a>=4
        def motor(k):
            return k if a-4==h else external
        weight=1+h
        total+=weight
        cost+=t*weight
        wins+=weight*(motor(v)!=motor(1-v))
    assert F(cost,total)==F(7,4) and total==wins

def replay():
    out=[]
    for life,rows in groupby(read('lives'),lambda r:int(r['life'])):
        last={}; fixed={}; m=0; episode=tick=0;ep_world=None;previous=None
        for row in rows:
            e,t,h,b,x,q,a,already=[int(row[k]) for k in ('episode','tick','H','b','X','state','code','locked')]
            assert 0<=a<6 and (h,b) in [(0,0),(0,1),(1,0)]and x in (0,1)
            if e!=episode:
                assert e==episode+1 and t==1 and (previous is None or previous>=4 or tick==8)
                slots=[0,0];ep_world=(h,b)
            else:assert t==tick+1 and previous<4 and (h,b)==ep_world
            assert t<=8 and q==slots[0]+3*slots[1]
            if q in fixed:assert a==fixed[q]
            elif last.get(q)==a:fixed[q]=a
            assert already==int(q in fixed)
            last[q]=a
            if a<4:
                u=x^(a//2)
                y=b^(u if h else x)
                slots[x^u]=1+(x^y)
            episode,tick,previous=e,t,a
            m+=1
        assert len(fixed)==8
        test(fixed)
        out.append(dict(life=life,episodes=episode,last_tick=tick,events=m,
            frozen=len(fixed),codes=''.join(str(fixed.get(i,'-')) for i in range(9)),
            expected_tests=F(7,4),controlled=1))
    row=read('direct')[0]
    assert len({r['life'] for r in out})==len(out)==int(row['passed'])
    assert int(row['n'])==sum(int(row[k])for k in ('passed','wrong','unreachable','pending'))
    return out

if __name__=='__main__':
    out=replay()
    if out:save('replay',out)
    print('Histories replayed',len(out),'events',sum(r['events']for r in out))

"""Exploratory follow-up. Same generators and grammar, new seeds. No reset."""
from experiment import *
from agent import Version,maskat,CYCLE,choose,WORLD,ALL
from collections import Counter
import statistics
extra=json.loads(Path('draw.json').read_text())['seed']
def samples(n,offset):
    rng=random.Random(extra+offset)
    for f in FAM:
        for i in range(n):
            yield f,i,rng.getrandbits(128),rng.getrandbits(128)

def control(kind,b,limit,slots=6):
    rng=random.Random(b)
    phase=rng.randrange(64);sign=rng.randrange(2)
    x=0
    base={}
    for i,a in enumerate(WARM):
        x=(x*2+a)&63
        obs=yield ('move',a)
        if i>=2:base[x&7]=obs
    v=Version();n=0;rows=[]
    for t in range(1,limit+1):
        S=v.current(t-1)
        if kind.startswith('cycle'):a=CYCLE[(t+phase)%64]^sign
        elif kind.startswith('random'):a=rng.randrange(2)
        else:a=choose(x,t,S,rng,4)
        x=(2*x+a)&63
        y=(yield ('move',a))^base[x&7]
        v.step(t,x,y)
        S=v.current(t)
        split=S&WORLD&maskat(t,x)
        unsure=bool(split and S^split)
        if kind.endswith('now'):take=unsure
        elif kind.endswith('fixed'):take=t%16==0
        else:take=unsure and y
        z=None
        if take and n<slots:
            z=(yield ('read',0))^base[x&7]
            v.ref(t,x,z);n+=1
        rows.append((a,y,z,v.current(t),n))
    return rows
def replay(w,kind,b,limit=96,slots=6,mode='normal'):
    base,t0,bad,src,(m,v,p,j),truth=w
    bot=control(kind,b,limit,slots)
    op,a=next(bot);x=0;t=-len(WARM)
    while True:
        if op=='move':
            x=(2*x+a)&127;t+=1
            basebit=base>>(x&7)&1
            effect=int(src!='none' and t>=t0 and x&m==v and t%p==j)
            if mode=='long':effect*=x>>6
            physical=basebit^(effect if src=='world' else 0)
            out=basebit^effect^int(t==bad and bad>0)
        else:out=physical if mode!='shared' else basebit^effect
        try:op,a=bot.send(out)
        except StopIteration as e:return e.value
def main():
    first=[]
    for f,i,s,b,kind in schedule(int(Path('test.seed').read_text()),150):
        if kind!='target_smart':continue
        w=world(f,s)
        rows=execute(w,kind,b)
        assert replay(w,'target_now',b)==rows
        first.append([f,i,w[1],sum(z!=None and t<w[1] for t,(_,_,z,_,_) in enumerate(rows,1)),sum(z!=None and y for a,y,z,S,n in rows)])
    save('audit',[['family','i','start','checks_before','checked_positives']]+first)
    data=[['family','i','seed','policy','steps','slots','checks','size','identified','alarm','wrong']]
    for f,i,s,b in samples(150,1):
        w=world(f,s)
        for pol in ['target_now','target_fixed','target_event','random_event','cycle_event']:
            for slots in ([1,2,6] if pol in ['target_event','cycle_event'] else [6]):
                r=replay(w,pol,b,224 if pol=='cycle_event' and slots==2 else 96,slots)
                for t in ([96,160,224] if len(r)>96 else [96]):
                    _,_,_,S,n=r[t-1]
                    assert S>>w[-1]&1
                    data.append([f,i,s,pol,t,slots,n,S.bit_count(),int(S.bit_count()==1),int(not S&1),0])
    save('fresh',data)
    summ=[['policy','steps','slots','family','n','identified','alarm','avg_checks']]
    for pol,t,slots in sorted(set(tuple(r[3:6]) for r in data[1:])):
        for family in ['all']+FAM:
            part=[r for r in data[1:] if r[3:6]==[pol,t,slots] and (family=='all' or family==r[0])]
            summ.append([pol,t,slots,family,len(part),sum(x[8] for x in part),sum(x[9] for x in part),statistics.mean(x[6] for x in part)])
            if family=='all':print(summ[-1],flush=True)
    save('fresh_summary',summ)
    rows=[['family','i','seed','mode','source','compatible','wrong_single','identified','truth_survives']]
    for f,i,s,b in samples(150,2):
        w=world(f,s)
        if f=='stable':continue
        for mode in ['shared','long']:
            r=replay(w,'cycle_event',b,224,2,mode)
            S=r[-1][3]
            full=w[-1] if mode=='shared' else None
            if mode=='long': # has hidden lag 7, no member of the grammar
                assert w[4][0]<64
            rows.append([f,i,s,mode,w[3],S.bit_count(),int(S.bit_count()==1 and S!=1<<w[-1] or S.bit_count()==1 and mode=='long'),int(S.bit_count()==1),int(full!=None and bool(S>>w[-1]&1))])
    save('outside',rows)
    print(Counter((r[3],r[4],r[5]==0,r[6],r[7]) for r in rows[1:]))
if __name__=='__main__':main()

"""One continuous history. Trigger on contradiction OR run a planned challenge.
Euler tour in the product of a shift register and a clock. No outside verdict."""
from followup import *
from collections import defaultdict

def tour(d,phase,context,rng):
    # State before the next action: phase of next observation and last d-1 bits.
    order={(p,x):rng.randrange(2) for p in range(6) for x in range(1<<(d-1))}
    used=Counter()
    stack=[((phase,context&((1<<(d-1))-1)),None)]
    backward=[]
    while stack:
        key,bit=stack[-1]
        p,x=key
        if used[key]==2:
            stack.pop()
            if bit is not None:backward.append(bit)
        else:
            a=order[key]^used[key];used[key]+=1
            stack.append((((p+1)%6,(2*x+a)&((1<<(d-1))-1)),a))
    seq=backward[::-1]
    assert len(seq)==6*(1<<d)
    return seq

def extend(b,force):
    rng=random.Random(b)
    x=0;base={}
    for i,a in enumerate(WARM):
        x=(2*x+a)&127
        y=yield ('move',a)
        if i>=2:base[x&7]=y
    v=Version()
    phase=rng.randrange(64);flip=rng.randrange(2)
    for t in range(1,225):
        a=CYCLE[(t+phase)%64]^flip
        x=(2*x+a)&127
        y=(yield ('move',a))^base[x&7]
        v.step(t,x,y)
    S=v.current(224)
    laws={(i+1)//2 for i in range(len(KEYS)) if S>>i&1}
    audit=force or len(laws)!=1
    if audit:
        d=7
        # Context counts exclude all pre-audit evidence.
        table=defaultdict(list)
        for rep in range(2):
            seq=tour(d,(t+1)%6,x,rng)
            for a in seq:
                x=(x*2+a)&127;t+=1
                y=(yield ('move',a))^base[x&7]
                table[t%6,x].append(y)
        assert len(table)==768 and all(len(q)==2 for q in table.values())
        conflict=[k for k,q in table.items() if q[0]!=q[1]]
        if len(conflict)>1:raise ValueError("outside one-error contract")
        for p,u in conflict:
            seq=[0]*((p-t-7)%6)+[u>>k&1 for k in range(6,-1,-1)]
            for a in seq:
                x=(x*2+a)&127;t+=1
                y=(yield ('move',a))^base[x&7]
            assert x==u and t%6==p
            table[p,u].append(y)
        law=sum((sum(bits)>=2)<<(128*p+u) for (p,u),bits in table.items())
    else:
        i=next(iter(laws))
        h=KEYS[2*i][0]
        law=sum(((h>>(p*64+u%64))&1)<<(p*128+u) for p in range(6) for u in range(128))
    if not law:return 0,'none',t,audit
    # Plan a <=12-action path to the next active point. No consumption before then.
    p,u=next((p,u) for p in range(6) for u in range(128) if law>>(128*p+u)&1)
    seq=[0]*((p-t-7)%6)+[u>>k&1 for k in range(6,-1,-1)]
    for a in seq:
        x=(x*2+a)&127;t+=1
        yield ('move',a)
    z=(yield ('read',0))^base[x&7]
    return law,('world' if z else 'meter'),t,audit

def evaluate(seed,b,force,w=None,late=False):
    rng=random.Random(seed)
    baseline=rng.randrange(256)
    if w is None:
        source=rng.choice(['world','meter'])
        target=rng.getrandbits(768)
        onset=rng.randint(1,32)
        glitch=rng.randint(225,1760)
    else:
        baseline,onset,glitch,source,(m,v,p,j),_=w
        target=sum((u&m==v and ph%p==j and u>=64)<<(128*ph+u)
                   for ph in range(6) for u in range(128))
        if late:glitch=rng.randint(225,1760)
    bot=extend(b,force);op,a=next(bot)
    x=0;t=-len(WARM);checks=0
    while True:
        if op=='move':
            x=(2*x+a)&127;t+=1
            base=baseline>>(x&7)&1
            effect=(target>>(128*(t%6)+x)&1) if t>=onset else 0
            y=base^effect^int(t==glitch and glitch>0)
        else:
            checks+=1
            y=base^(effect if source=='world' else 0)
        try:op,a=bot.send(y)
        except StopIteration as e:
            law,origin,last,audit=e.value
            assert checks<=1 and t==last
            return int(law==target),int(source==origin and law==target),t,int(audit),checks

if __name__=='__main__':
    rows=[['family','i','forced','matched','correct_with_source','moves','expanded','read']]
    for f,i,s,b in samples(150,2):
        if f=='stable':continue
        w=world(f,s)
        for forced in (0,1):
            rows.append([f,i,forced,*evaluate(s,b,forced,w)])
    for i,(_,_,s,b) in enumerate(samples(50,5)):
        rows.append(['unstructured',i,1,*evaluate(s,b,1)])
    save('economy',rows)
    for kind in ['imposed','free']:
        for forced in [0,1]:
            sub=[r for r in rows[1:] if (r[0]=='unstructured')==(kind=='free') and r[2]==forced]
            if sub:print(kind,forced,len(sub),sum(r[4] for r in sub),sum(r[6] for r in sub),max(r[5] for r in sub))

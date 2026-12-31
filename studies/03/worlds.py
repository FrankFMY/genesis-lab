import random
from collections import deque
FAMILIES=['random','ring','memory','twin_open','twin_closed','rare']
def make(family,seed):
    r=random.Random(seed)
    n=r.randint(3,14)
    tag=''
    if family=='random':
        c=[r.randrange(2) for _ in range(n)]
        g=[[(i+1)%n,r.randrange(n),r.randrange(n)] for i in range(n)]
    elif family=='ring':
        c=[int(i==0) for i in range(n)]
        jump=r.randrange(n)
        g=[[(i+1)%n,(i-1)%n,(i+jump)%n] for i in range(n)]
    elif family=='memory':
        d=r.randint(2,5)
        c=[i>>(d-1) for i in range(1<<d)]
        g=[[(2*i)%(1<<d),(2*i+1)%(1<<d),i>>1] for i in range(1<<d)]
        tag=str(d)
    elif family.startswith('twin'):
        # First two actions cover a 2n-cycle, the indicator repeats every n.
        c=[int(i%n==0) for i in range(2*n)]
        g=[[(i+1)%(2*n),(i-1)%(2*n),
            (0 if i<n else 1) if family=='twin_open' else (i+2)%(2*n)]
           for i in range(2*n)]
        tag=str(n)
    elif family=='rare':
        length=r.randint(5,14)
        target=tuple(r.randrange(2) for _ in range(length))
        c=[0]*length+[1]
        g=[]
        for i in range(length+1):
            row=[]
            for a in range(3):
                w=target[:i]+(a,)
                row.append(max(j for j in range(length+1) if not j or w[-j:]==target[:j]))
            g.append(row)
        tag=''.join(map(str,target))
    else:raise ValueError(family)
    perm=[0,1];r.shuffle(perm);perm.append(2)
    if family=='rare':tag=''.join(str(perm.index(int(b))) for b in tag)
    ids=list(range(1,len(c)));r.shuffle(ids);ids.insert(0,0)
    flip=r.randrange(2)
    return (tuple(c[i]^flip for i in ids),
            tuple(tuple(ids.index(g[i][a]) for a in perm) for i in ids)),tag

def runword(world,w):
    c,g=world
    i=0
    obs=[c[i]]
    for a in w:
        i=g[i][a]
        obs.append(c[i])
    return tuple(obs)

def execute(agent,world,log=None):
    w=next(agent)
    while True:
        obs=runword(world,w)
        if log is not None:log.append([w,obs])
        try:w=agent.send(obs)
        except StopIteration as e:return e.value

def witness(a,b,k):
    c,g=a; d,h=b
    queue=deque([(0,0,())])
    seen={(0,0)}
    while queue:
        i,j,w=queue.popleft()
        if c[i]!=d[j]:return w
        for t in range(k):
            pair=g[i][t],h[j][t]
            if pair not in seen:
                seen.add(pair)
                queue.append((*pair,w+(t,)))
    return None

def counts(world,k):
    c,g=world
    nodes=[0]
    for i in nodes:
        for j in g[i][:k]:
            if j not in nodes:nodes.append(j)
    labels={i:c[i] for i in nodes}
    while True:
        classes={}
        new={}
        for i in nodes:
            sig=labels[i],tuple(labels[j] for j in g[i][:k])
            new[i]=classes.setdefault(sig,len(classes))
        if len(set(labels.values()))==len(classes):return len(nodes),len(classes)
        labels=new

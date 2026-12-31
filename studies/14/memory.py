from matched import *
def pieces(v):
    seen={}
    return [seen.setdefault(x,len(seen))for x in v]
def flat():
    # Flatten the four clocks into a single integer ID. No direct addressing in the compiled system.
    z=load('timer');r,s=z['r'],z['s'];t=position(z)
    states=list(product(I,repeat=4));ix={x:i for i,x in enumerate(states)}
    rows=[];legal=[];raw=[];outputs=[]
    for i,h in enumerate(states):
        x=[ix[tick(h,j,r,s)] for j in [-1,0,1,2,3]]
        def nextblock(word,j):
            y=list(h);y[j]=z[word][h[j]]
            return ix[tuple(y)]
        q=[nextblock(w,j)for j in range(4)for w in 'pq']
        b=ballot0(t,h);outputs.append(b)
        for k,(a,c) in enumerate(combinations(range(4),2)):
            assert choose(r,h,a,c)=={'L':a,'R':c,'=':None}[b[k]]
        rows.append(dict(state=i,labels=signature(h),answers=b,**dict(zip(['idle','a','b','c','d'],x)),**{'m'+str(k):u for k,u in enumerate(q)}))
        raw.append(x);legal.append(q)
    write('flat',rows)
    summary={}
    for name,graph in [('pairs',legal),('ticks',raw)]:
        reach={0};lens=[1]
        while True:
            new=reach|{y for x in reach for y in graph[x]}
            if new==reach:break
            reach=new;lens.append(len(reach))
        assert len(reach)==625
        partition=pieces(outputs);parts=[len(set(partition))]
        while True:
            w=pieces((partition[i],tuple(partition[j]for j in graph[i])) for i in range(len(ix)))
            if partition==w:break
            partition=w;parts.append(len(set(w)))
        assert parts[-1]==625
        summary[name]=dict(reached=lens,classes=parts)
    # Check every legal block via the compiled raw table.
    for i in range(len(states)):
        for j in range(4):
            for k,ch in enumerate('pq'):
                x=i
                for c in event(j,ch):x=raw[x][1+c]
                assert x==legal[i][2*j+k]
    print(summary);dump('minimize',summary)
def hidden():
    z=load('timer');r,s=z['r'],z['s'];t=position(z)
    rows=[];counts=Counter()
    for seq0 in permutations(I,4):
        h=[t.index(f)for f in seq0]
        acc=Counter()
        for d in range(5):
            for i,j in permutations(range(4),2):
                acc[i,j]+=choose(r,h,i,j)==i
            h=[r[x]for x in h]
        triangles=0
        for a,b,c in combinations(range(4),3):
            triangles+=len({acc[a,b]>2,acc[b,c]>2,acc[c,a]>2})==1
        rows.append(dict(initial=signature(seq0),cycles=triangles,**{str(i)+str(j):acc[i,j]for i,j in combinations(range(4),2)}))
        counts[triangles]+=1
    write('phase',rows)
    print('triangles',counts)
    for name in ('0123','4123'):print(next(x for x in rows if x['initial']==name))
def make():
    import tempfile,subprocess,os
    with tempfile.TemporaryDirectory()as d:
        path=d+'/switch'
        subprocess.run([os.environ.get('CXX','g++'),'-O3','-march=native','-std=c++17','switch.cpp','-o',path],check=True)
        subprocess.run([path],check=True)
if __name__=='__main__':flat();hidden();make()

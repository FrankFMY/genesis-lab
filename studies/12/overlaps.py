from hazard import *
def check(word,target):
    # Return first failure of running requirement, over paths with at most one flip.
    tape=[int(x) for x in word];clean=target;c=0;A=set()
    for i,z in enumerate(tape):
        A.update((clean^(1<<j),c) for j in range(6))
        def nxt(x,d):
            y=int(F[64*z+x]&63)
            return y,(d+1 if y!=target else 0)
        clean,c=nxt(clean,c)
        A={nxt(x,d) for x,d in A}
        if c>=4 or any(d>=4 for x,d in A):return i+1
    return 0
def run(target):
    a=[(tuple(d[k] for k in 'abcd'),d['first']) for d in read(f'safe{target}.csv')]
    assert all(not check(w,target) for w,j in a)
    start={w:j for w,j in a};stats=[]
    for depth in range(2):
        stats.append(dict(target=target,depth=depth,candidates=len(start),maxlen=max(map(len,start),default=0)))
        print(stats[-1])
        if not start:break
        if depth==1:break
        nex={}
        for w,i in start.items():
            for v,j in a:
                if w[i:]!=v[:len(w)-i]:continue
                q=w[:i]+v
                if check(q,target):continue
                nex[q]=i+j
        start=nex
        if len(start)>100000:break
    print(list(start)[:2]);return stats
if __name__=='__main__':write('overlap.csv',run(3)+run(27))

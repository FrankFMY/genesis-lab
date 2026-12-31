from free import *
import sys
if __name__=='__main__':
    i=int(sys.argv[1])
    S=[3295791716,11,i]
    # The seed column gives the stream index for the two large series.
    rng=np.random.default_rng(S)
    n=24;N=50_000_000;h=25000
    total=Counter();groups=set();selected=[];winners=set();allcycles=[];seen=Counter()
    for start in range(0,N,h):
        a=rng.integers(0,256,(h,n),dtype=np.uint8)
        x=rng.integers(0,1<<n,h,dtype=np.int64)
        for sign in [1,-1]:
            pos=np.nonzero(((a==105)|(a==150))&(np.roll(a,-sign,axis=1)==150))
            for j,u in zip(*pos):
                ix=[(int(u)+(k-1)*sign)%n for k in range(n)]
                rules=[int(a[j,k]) if sign==1 else reverse(int(a[j,k])) for k in ix]
                z=sum((int(x[j])>>k&1)<<k1 for k1,k in enumerate(ix))
                tail,cyc=trajectory(rules,z)
                c=counts(cyc);group=start+int(j)
                groups.add(group);total['candidates']+=1;total[f"support_{c['support']}"]+=1
                seen[(c['support'],c['period'],c['correct'],c['q'],c['qy'],c['qq'],c['yy'])]+=1
                if c['support']==8:
                    for m in ['q','qy','qq','yy']:total['beat_'+m]+=int(c['correct']>c[m])
                if c['strict']:
                    winners.add(group)
                    selected.append(dict(stream=i,trial=group,site=int(u),direction=sign,rule=rules[1],rules=' '.join(map(str,rules)),initial=z,first=cyc[0],transient=len(tail),**c))
                    total['strict']+=1;total['strict_yy']+=int(c['correct']>c['yy'])
                    allcycles.append(dict(key=[i,group,int(u),sign],tail=tail,cycle=cyc))
    save(f'big{i}.json',dict(stream=i,seed=S,runs=N,candidate_worlds=len(groups),strict_worlds=len(winners),**total,successes=selected))
    save(f'cycles{i}.json',allcycles)
    write(f'hist{i}.csv',[dict(zip(['support','period','correct','q','qy','qq','yy','total'],list(key)+[v])) for key,v in sorted(seen.items())])
    print(i,len(groups),len(winners),total)

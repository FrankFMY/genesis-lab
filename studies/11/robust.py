"""Recompute every basin's scores, selected counterfactuals and full H metrics."""
from selected import *
def controls(C):
    n=len(C)
    def T(i):return C[i%n]
    w=[(T(i)&1,T(i-1)&1,T(i-1)>>3&1,T(i-2)>>3&1,T(i)>>3&1,T(i+1)>>3&1,T(i+2)>>3&1,T(i+1)>>1&1) for i in range(n)]
    def score(y,subset):
        c=defaultdict(Counter)
        for t in w:c[tuple(t[k] for k in subset)][t[y]]+=1
        return sum(max(cc.values()) for cc in c.values())
    def mx(y,n):return max(score(y,subset) for subset in combinations(range(y),n))
    a=sum(t[4]==t[7] for t in w);b=sum(t[6]==t[7] for t in w)
    return dict(period=n,support=len(set(t[:3] for t in w)),now=a,future=b,now2=mx(4,2),later2=mx(6,2),now3=mx(4,3),later3=mx(6,3),q0v=score(4,[0,1,2]),fv=score(6,[0,1,2]))
def group_stats():
    zs=[]
    for i in (0,1):
        a=[{k:int(v) for k,v in r.items()} for r in rows(f'rich{i}.csv')]
        for test in ['basic','now','future','both']:
            for inv in [0,1]:
                def win(r,t,k=None):return (r['period']-r[t] if inv else r[t])>r[k or t+'_best']
                b=[r for r in a if ((win(r,'now') and win(r,'future')) if test=='both' else win(r,'now','baseline') if test=='basic' else win(r,test))]
                z=dict(stream=i,test=test,invert=inv,locations=len(b),worlds=len(set((r['batch'],r['trial']) for r in b)),without150=sum(not r['initial_has150'] for r in b))
                zs.append(z)
    write('strong_counts.csv',zs)
def main():
    group_stats()
    ds=[];detail=[];summary=[]
    for name,r in selected().items():
        H,F,C=openworld(r);p=int(r['site']);d=int(r['direction'])
        sig=measures(C,F);comp=controls(C);n=len(C)
        assert comp['now']>comp['now2'] and comp['future']>comp['later2']
        assert sig['future_rich']==comp['later2'] and sig['strong_base']==comp['now2']
        final=H[-1]['rules']
        def basin(z):
            tail,cs=loop(z,lambda x:strans(final,x))
            return min(cs)
        home=basin(H[-1]['z'])
        orig=int(r['initial'])
        alt=[]
        for j in range(24):
            z=orig^(1<<j)
            for s in H[:-1]:z=strans(s['rules'],z)
            alt.append(int(basin(z)==home))
        cycles={};blocks=[]
        for w in rows('basins.csv'):
            if w['case']!=name:continue
            u=int(w['cycle_min']);tail,cs=loop(u,lambda x:strans(final,x))
            assert not tail and u==min(cs) and len(cs)==int(w['period'])
            c=[align(final,z,p,d)[1] for z in cs]
            z=controls(c)
            assert int(u==home)==int(w['is_original'])
            both=int(z['support']==8 and z['now']>z['now2'] and z['future']>z['later2'])
            block={**w,**z,'both':both}
            blocks.append(block);detail.append(block);cycles[u]=both
        basins={}
        for m in ['natural','fixed']:
            assert sum(int(x[m]) for x in blocks)==2**24
            basins[m]=sum(int(x[m]) for x in blocks if x['both'])
        # At time of the estimate invert one of its two memory cells or the prediction
        # and test whether the original cycle is regained. Compare all other sites.
        returns=[]
        for j in range(24):
            _,Z=loop(int(r['entry']),lambda x:strans(final,x))
            returns.append(sum(basin(z^(1<<j))==home for z in Z))
        orig_answers={**sig,**comp,**basins,'onebit_starts':sum(alt),'home':home,'cycle_count':len(blocks),'passes':sum(v['both'] for v in blocks),'stay_pred':returns[p],'stay_partner':returns[(p+d)%24],'stay_sum':sum(returns)}
        print(name,orig_answers)
        summary.append(dict(case=name,**orig_answers))
        ds.append(dict(name=name,meta=r,checks=orig_answers,history=H,aligned=F,cycle=C,single_flips=alt,returns=returns))
    write('all_scores.csv',detail);write('robust.csv',summary);save('detailed.json',ds)
if __name__=='__main__':main()

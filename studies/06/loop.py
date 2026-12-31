"""One-party feedback and grouping two parties. Finite, classical, normalized circuit products."""
from decision import *
import numpy as np
from pathlib import Path
import csv
def merges():
    all_counts=[]
    for i,j in combinations(R,2):
        k=3-i-j
        joint=np.array(list(product(range(4),repeat=4)),dtype=np.int16)
        singled=np.array(list(product(range(2),repeat=2)),dtype=np.int16)
        addresses=np.arange(8,dtype=np.int16)
        def select(s):return ((s>>i)&1)+2*((s>>j)&1)
        def solo(s):return (s>>k)&1
        z=np.array(W)
        cnt=np.zeros((len(W),256,4),dtype=np.int8)
        for a in X:
            cnt+=((joint[:,select(z[:,a])].T==select(a))[:,:,None] & (singled[:,solo(z[:,a])].T==solo(a))[:,None,:])
        assert np.all(cnt.sum(axis=(1,2))==1024)
        all_counts.append(cnt)
    return np.stack(all_counts,axis=1)
def main():
    stats={}
    for n in range(2,5):
        h=np.array(list(product(range(n),repeat=n)))
        matches=np.sum(h[:,h]==np.arange(n)[None,None,:],axis=2)
        stats[n]=dict(channels=len(h),rules=len(h),total=matches.size,valid=int(np.sum((matches==1).all(axis=1))),some_no=int(np.sum((matches==0).any(axis=1))),some_many=int(np.sum((matches>1).any(axis=1))))
    stats['binary_grid']=0
    for a,b in product(range(101),repeat=2):
        p=((100-a,a),(100-b,b))
        z=[p[i][0]+p[j][1] for i,j in product(range(2),repeat=2)]
        assert max(z)-100==100-min(z)==abs(b-a)
        stats['binary_grid']+=1
    cnt=merges()
    with open('merges.csv','w',newline='') as f:
        out=csv.writer(f);out.writerow(['id','order','valid_mergers','zero_of_3072','one_of_3072','many_of_3072'])
        for idx,w in enumerate(W):
            a=cnt[idx]
            out.writerow([idx,'fixed' if fixed(w) else 'dynamic' if idx<len(C) else 'no_first',int((a==1).all(axis=(1,2)).sum()),int((a==0).sum()),int((a==1).sum()),int((a>1).sum())])
    st=[]
    for group in ('fixed','dynamic','no_first'):
        indices=[i for i,w in enumerate(W) if group==('fixed' if fixed(w) else 'dynamic' if i<len(C) else 'no_first')]
        a=cnt[indices]
        st.append(dict(group=group,valid_mergers={int(j):int(s) for j,s in co.Counter((a==1).all(axis=(2,3)).sum(axis=1)).items()},zero=int((a==0).sum()),one=int((a==1).sum()),many=int((a>1).sum())))
    stats['groups']=st
    print(stats)
    Path('loops.json').write_text(json.dumps(stats,indent=2))
if __name__=='__main__':main()

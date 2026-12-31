import sys,csv,math,random,statistics as st
from collections import defaultdict
from pathlib import Path
from experiment import FAM,save
def read(name):
    with open(name+'.csv') as f:return list(csv.DictReader(f))
def summary(stage):
    groups=defaultdict(list)
    for r in read(stage):
        for f in [r['family'],'all']:
            groups[int(r['time']),f,r['policy']].append(r)
    out=[['t','family','policy','n','identified','alarmed','mean_checks','median_count','law_only']]
    for key,rs in sorted(groups.items()):
        # order 0, (1,2), (3,4), ... correspond to effects
        law=sum(len({(i+1)//2 for i,c in enumerate(bin(int(r['set_hex'],16))[2:][::-1]) if c=='1'})==1 for r in rs)
        out.append([*key,len(rs),sum(int(r['correct']) for r in rs),sum(int(r['alarm']) for r in rs),
                    st.mean(int(r['checks']) for r in rs),st.median(int(r['count']) for r in rs),law])
    save(stage+'_summary',out)
    diffs=[]
    for f in FAM:
        x,y=({r['i']:int(r['correct']) for r in groups[96,f,p]} for p in ['target_smart','random_fixed'])
        diffs.append([x[j]-y[j] for j in sorted(x)])
    n=sum(map(len,diffs))
    w=sum(row.count(1) for row in diffs);l=sum(row.count(-1) for row in diffs)
    rng=random.Random(int(Path(stage+'.seed').read_text())+1)
    b=sorted(sum(sum(rng.choices(row,k=len(row))) for row in diffs)/n for _ in range(10000))
    p=min(1.,2*sum(math.comb(w+l,k) for k in range(min(w,l)+1))/2**(w+l))
    save(stage+'_contrast',[['wins','losses','delta','low','high','p'],[w,l,(w-l)/n,b[249],b[9749],p]])
    print(w,l,(w-l)/n,b[249],b[9749],p)
if __name__=='__main__':summary(sys.argv[1])

import csv,math,random,statistics as st,sys
from collections import Counter,defaultdict
from worlds import FAMILIES
from study import POL
from pathlib import Path
def save(f,data):
    with open(f+'.csv','w',newline='') as fp:csv.writer(fp).writerows(data)
def main(s):
    data=list(csv.DictReader(open(s+'.csv')))
    assert len(data)==(480 if s=='pilot' else 11520)
    groups=defaultdict(list)
    for r in data:
        for f in [r['family'],'all']:groups[int(r['buttons']),int(r['budget']),f,r['policy']].append(r)
    out=[['buttons','budget','family','policy','n','exact','fraction','median_cost','median_min','median_learned','median_shortest_failure','expansion_runs']]
    for key,rs in sorted(groups.items()):
        ok=sum(int(r['exact']) for r in rs)
        errs=[len(r['witness']) for r in rs if not int(r['exact'])]
        out.append([*key,len(rs),ok,ok/len(rs),*[st.median(int(r[v]) for r in rs) for v in ['spent','minimum','learned']],st.median(errs) if errs else '-',sum(int(r['rounds'])>1 for r in rs)])
    save(s+'_summary',out)
    def cases(k,b,f,p):return {int(r['i']):int(r['exact']) for r in groups[k,b,f,p]}
    pos=neg=0
    diffs=[]
    for f in FAMILIES:
        a,c=[cases(2,5000,f,p) for p in ['target','random']]
        delta=[a[i]-c[i] for i in sorted(a)]
        pos+=delta.count(1);neg+=delta.count(-1);diffs.append(delta)
    n=pos+neg
    pv=min(1.,2*sum(math.comb(n,i) for i in range(min(pos,neg)+1))/2**n)
    rng=random.Random(int(Path(s+'.seed').read_text())+1)
    total=sum(map(len,diffs))
    rep=sorted(sum(sum(rng.choices(d,k=len(d))) for d in diffs)/total for _ in range(10000))
    print('target better, worse, delta, 95% interval, McNemar p',pos,neg,(pos-neg)/total,rep[249],rep[9749],pv)
    save(s+'_contrast',[['wins','losses','delta','low','high','p'],[pos,neg,(pos-neg)/total,rep[249],rep[9749],pv]])
if __name__=='__main__':main(sys.argv[1])

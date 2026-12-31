from model import *
best={}
for r in read('periodic.csv',False):
    for key in ('p01','p05','p10','p25'):
        t=(0 if r['target']=='3' else 1,int(key[1:]))
        best[t]=max(best.get(t,0),float(r[key]))
a=[]
for r in read('survival.csv',False):
    home=int(r['home']=='B');k,d,t,p=[int(r[z]) for z in ('exposed','deadline','ticks','pct')]
    if t<16:continue
    a.append([home,k,d,t,p]+[float(r[z]) for z in ('natural','baseline','best')]+[best[(home,p)] if (k,d,t)==(6,4,256) else None])
Path('Genesis-12-Lab.html').write_text(Path('lab.in').read_text().replace('__DATA__',json.dumps(a,separators=(',',':'))))

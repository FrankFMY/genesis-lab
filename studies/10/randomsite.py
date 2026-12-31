from descent import traces
from world import *
import numpy as np
def position():
    m=65536
    valid=set(int(r['packet']) for r in csv.DictReader(open(OUT/'records.csv')) if r['rule']=='90')
    orbit_rows=list(csv.DictReader(open(OUT/'orbits.csv')))
    canon=np.array([min(rot(i,j,16) for j in range(16)) for i in range(m)],dtype='uint32')
    pairs=[traces(16,j) for j in range(48)]
    rows=[];summary={}
    for mode in ('fixed','canonical'):
        laws=sum(1 for r in orbit_rows if r['mode']==mode for p in r['packets'].split() if int(p) in valid)
        tr=np.array([np.where(mask==255,h if mode=='fixed' else canon[h],m) for h,mask in pairs])
        # Exact integer path counts on the first 6 layers. Then normalized in double precision.
        counts=np.r_[np.ones(m,dtype='int64'),np.int64(0)]
        result={}
        for d in range(1,65):
            if d<=6:
                counts[:m]=counts[tr].sum(0)
                den=48**d;v=counts/den
                if d<=3:result[d]=(int(counts.max()),den,int((counts==den).sum()))
            else:
                v[:m]=v[tr].mean(0)
            rows.append(dict(mode=mode,generation=d,mean=float(v[:m].mean()),max=float(v.max())))
        summary[mode]=dict(orbits_self_records=laws,first=result,probabilities=[v for v in rows if v['mode']==mode and v['generation'] in [1,2,4,8,16,32,64]])
    write('random_sites.csv',rows)
    return summary
if __name__=='__main__':print(position())

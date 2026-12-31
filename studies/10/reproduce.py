"""Recompute all numerical files locally. No network, external data or wall-clock seeds."""
from world import OUT,scan,training,write,json
from cycles import cycles,catalogue
from learn import orientation
from descent import allmaps
from more import representations,waves,demonstrate
from controls import controls
from randomsite import position
from sharing import sharing
from branching import branch
from certificate import certificate
from limits import limits
if __name__=='__main__':
    data={}
    def work(k,f,*a):
        print('Computing',k,flush=True)
        data[k]=f(*a)
        return data[k]
    work('doubling',scan)
    basic=work('learning',training)
    work('orientation8',orientation,8,[1,2,3])
    work('orientation12',orientation,12,[1,2,3,4,5])
    enhanced=work('robust_words',catalogue)
    work('cycles',cycles,basic['correct'],enhanced)
    for name in ['allmaps','representations','waves','demonstrate','controls','position','sharing','branch','certificate','limits']:
        work(name,globals()[name])
    (OUT/'summary.json').write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')

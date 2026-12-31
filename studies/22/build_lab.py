"""Pack measured data into a self-contained lab. No imports beyond the standard library."""
from common import read,HERE
import json
s={}
for r in read('summary'):
    keys=['P','N','R','hits','right_P','off_P','off_hits']
    s.setdefault(r['study'],{}).setdefault(r['mode'],[]).append([float(r[k])if r[k]else None for k in keys])
dur={}
for r in read('duration')+read('repairs'):
    m=r.get('method','raw')+'-'+r['batch']+'-'+r['flips']
    dur.setdefault(m,[]).append([int(r['hits']),int(r['perfect']),int(r['constant'])])
curve=[int(r['P'])/int(r['n'])for r in read('echo_bins')]
dire={}
for r in read('direction'):
    dire.setdefault(r['world']+r['depth'],[]).append([int(r['P6'])/3072,int(r['success168'])/86016])
data=dict(result=s,dur=dur,curve=curve,dire=dire)
src=(HERE/'lab.in').read_text()
assert src.count('@DATA@')==1
(HERE/'Genesis-22-Lab.html').write_text(src.replace('@DATA@',json.dumps(data,separators=(',',':'))))

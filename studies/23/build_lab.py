"""Embed measured rates and disjoint time bins, without network dependencies."""
from common import read,HERE
import json
s={}
for r in read('summary'):
    if r['study'] not in ['match','consensus','active']:continue
    dest=s.setdefault(r['study'],{}).setdefault(r['mode'],{})
    dest[r['case']]={k:float(v)for k,v in r.items()if k in 'W E N prior right other joint test_W test_E alternate'.split() and v}
bins=[[[]for d in range(2)]for j in range(3)]
for r in read('consensus_bins'):
    bins[int(r['stage'])][int(r['weak'])].append([int(r['end']),int(r['n']),int(r['W'])])
replay={r['weak']+r['synthetic']+r['accept']:{k:float(r[k])for k in ('selected','fair','gain','forceW','forceE')}for r in read('contrast')}
src=(HERE/'lab.in').read_text()
assert src.count('@DATA@')==1
(HERE/'Genesis-23-Lab.html').write_text(src.replace('@DATA@',json.dumps([s,bins,replay],separators=(',',':'))))

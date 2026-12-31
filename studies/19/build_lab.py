"""Embed only the data used in the offline exploration."""
import json
from common import HERE,read

blocks=[[]for _ in range(192)]
for r in read('blocks'):
    if r['mode']=='trace3':
        blocks[int(r['id'])].append([int(r['world'])]+[int(r[f'w{x:03b}'])for x in range(8)])
trace=[[int(r[k])for k in ('block','episode','first','second','new_sum')]for r in read('example')]
codes=[[int(r['index']),r['table']] for r in read('traces') if r['condition']=='drift']
data=json.dumps([blocks,trace,codes],separators=(',',':'))
template=(HERE/'lab.in').read_text()
assert template.count('@DATA@')==1
(HERE/'Genesis-19-Lab.html').write_text(template.replace('@DATA@',data))

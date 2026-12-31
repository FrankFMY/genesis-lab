"""Embed all retained event logs. No network resources are required."""
from common import HERE,read
import json
from audit_lives import replay

agents=[]
events=read('lives')
for life in sorted(replay(),key=lambda x:x['events']):
    logs=[[int(r[k])for k in ('episode','tick','H','b','X','state','code','locked')]
          for r in events if int(r['life'])==life['life']]
    assert len(logs)==life['events']
    agents.append(dict(id=life['life'],codes=life['codes'],events=logs))
options=''.join(f'<option value="{i}">№ {ag["id"]:,} · {len(ag["events"])} шагов</option>'.replace(',',' ')
                for i,ag in enumerate(agents))
text=(HERE/'lab.in').read_text().replace('__AGENTS__',options).replace('__DATA__',json.dumps(agents,separators=(',',':')))
(HERE/'Genesis-18-Lab.html').write_text(text)

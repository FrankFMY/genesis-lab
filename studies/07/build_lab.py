from pathlib import Path
import json
from audit import laws5,read
from construct import plan
f,g=laws5()
def score(v):
    return sum(int(i).bit_count()*10+(int(i).bit_count()==2) for i in v)
a=json.loads(Path("audit.json").read_text())
F=sorted(f.tolist(),key=score,reverse=True)[:500]
F.append(a["F"])
d=dict(F=F,example=json.loads(Path("example.json").read_text()),word=''.join(map(str,plan(3))),
       hard=next(x['word'] for x in read('checks28.csv') if x['first24']!=x['through']),upper=a['U'],weak=a['weak'])
Path("Genesis-7-Lab.html").write_text(Path("lab.in").read_text().replace("__DATA__",json.dumps(d,separators=(',',':'))))

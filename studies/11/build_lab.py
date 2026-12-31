from model import *
x=json.loads((OUT/'detailed.json').read_text())
a=[dict(x=x[i]['history'][0]['z'],F=x[i]['history'][0]['rules'],p=int(x[i]['meta']['site']),s=int(x[i]['meta']['direction'])) for i in [1,0,2]]
(ROOT/'Genesis-11-Lab.html').write_text((ROOT/'lab.in').read_text().replace('__DATA__',json.dumps(a)))

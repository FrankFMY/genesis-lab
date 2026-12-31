from pathlib import Path
import json,csv
def read(n):return list(csv.DictReader(open('results/'+n+'.csv')))
rows=read('resources')
bounds=read('bounds_probability')
data=[]
for mode in ['fixed','canonical']:
    for r in ['1','2','48']:
        def select(s):return s['mode']==mode and s['sites']==r
        b=next(s for s in bounds if select(s))
        series=[[1]+[float(v[k]) for v in rows if select(v)] for k in ['tree','twins','one_slot']]
        data.append(dict(series=series,limit=(float(b['lower'])+float(b['upper']))/2,K=int(b['critical_K'])))
Path('Genesis-10-Lab.html').write_text(Path('lab.in').read_text().replace('__DATA__',json.dumps(data,separators=(',',':'))))

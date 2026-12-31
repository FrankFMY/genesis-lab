"""Generate the self-contained Russian lab from the public CSV files."""
import json
from common import read,HERE

def fields(row,*keys):
    return [float(row[k]) for k in keys]

series={}
for r in read('summary'):
    m=r['mode']
    series[m]=[fields(r,'mean','base','hint','low','high'),[]]
    for b in range(3):
        points=[[int(t['chosen_first']),int(t['n'])] for t in read('curve')
                if t['mode']==m and int(t['block'])==b]
        assert len(points)==13
        series[m][1].append(points)
phases=[fields(r,'mean','port','hint') for r in read('recovery_summary') if r['mode']=='free']
cells={}
for mode in ('linked','echo'):
    table=[[None]*8 for _ in range(512)]
    for r in read('cells_'+mode):
        i=int(r['id'])
        key=4*(int(r['colour'])^(i%2))+(int(r['private'])^int(r['flip']))
        assert table[i][key] is None
        table[i][key]=[int(r['n'+k]) for k in ['00','01','10','11']]
    assert all(all(row)for row in table)
    cells[mode]=table
ordinary={r['mode']:fields(r,'conflict','agree')for r in read('ordinary')}
steady=[fields(r,'slots','KR','SR')for r in read('stationary')]
data=json.dumps([series,phases,cells,ordinary,steady],separators=(',',':'))
template=(HERE/'lab.in').read_text()
assert template.count('@DATA@')==1
(HERE/'Genesis-20-Lab.html').write_text(template.replace('@DATA@',data))

"""Populate the offline lab from exact trajectories and the separate simulations."""
import json
from common import F,HERE,read,T

curves={}
base={(x['mechanism'],int(x['trial'])):float(x['p_self'])for x in read('free')}
blind={int(x['trial']):float(F(x['exact']))for x in read('blind_free')}
for x in read('trials')+read('blind_trials'):
    mode=x.get('mode',x.get('condition'))
    if mode in ('inverted','output','override','full'):continue
    t=int(x['trial'])
    q=base['fresh',t]
    if mode=='external':q=1-q
    if mode in ['with_source','untied']:q=.5
    if mode=='four_slots':q=blind[t]
    if mode=='opposed':q=base['opposed',t]
    if mode=='frozen':q=base['frozen_mean_0',t]
    if mode=='erase' and t>T:q=base['fresh',t-T] if t<=2*T else 1-base['fresh',T+1]
    row=curves.setdefault(mode,dict(p=[],hits=[],n=int(x['runs'])))
    assert t==1+len(row['p'])
    row['p'].append(q)
    row['hits'].append(int(x.get('self_choices',x.get('matching'))))
assert len(curves)==8 and all(len(r['p'])==65 for r in curves.values())
text=(HERE/'lab.in').read_text().replace('__CURVES__',json.dumps(curves,separators=(',',':')))
(HERE/'Genesis-17-Lab.html').write_text(text)

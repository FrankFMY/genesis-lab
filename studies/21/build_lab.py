"""Assemble the Russian offline explorer from verified tables."""
from common import read,HERE
from audit import Stream,seeds,shuffle,transform
import json

def selected(r,*k):return [float(r[s])for s in k]
first={r['mode']:selected(r,'mean','now','later') for r in read('effects')}
obj={r['mode']:selected(r,'pick','now','later')for r in read('outcomes') if r['study']=='objects'}
links=read('glimpses')
all_waves=read('waves')
worlds=[]
for i,row in enumerate(links):
    responses=[[int(w['a'+str(k)])//4096 for k in range(12)]for w in all_waves[3*i:3*i+3]]
    worlds.append([row[k] for k in ('cue_topic','ab','bc','cd','other_cd')]+[responses])
curves=[[int(r['exposures']),str(r['epsilon']),float(r['share'])]for r in read('sensitivity')if r['links']=='3']
# Independent decoding of the first world's inter-display symbol maps.
m=Stream(Stream(seeds[22])())
layers=[(shuffle(m,3),[shuffle(m,4)for _ in range(3)])for _ in range(3)]
lessons=[]
for h in range(3):
    g=[r for r in read('examples')if int(r['context'])==h]
    r=g[0];j=int(r['topic']);a=int(r['coordinate'])
    assert r['source']==r['request']
    mapping=[]
    for symbol in range(4):
        v=[symbol]*3
        for layer in layers:v=transform(layer,v)
        mapping.append(v[j])
    demo=[[int(q['object']),int(q['answer'])]for q in g]
    assert all(mapping[v]==int(r['target_code'][x>>(2*a)&3]) for x,v in demo)
    lessons.append([demo,mapping,a,r['target_code']])
bundle=[first,obj,worlds,curves,lessons]
template=(HERE/'lab.in').read_text()
assert template.count('@DATA@')==1
(HERE/'Genesis-21-Lab.html').write_text(template.replace('@DATA@',json.dumps(bundle,separators=(',',':'))))

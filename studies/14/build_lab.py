from basics import *
z=load('timer')
d=dict(r=z['r'],s=z['s'],selected=load('episode')['config'],switches=[[int(i) for i in v['masks'].split()]for v in read('switch')])
(BASE/'Genesis-14-Lab.html').write_text((BASE/'lab.in').read_text().replace('__LAB_DATA__',json.dumps(d,separators=(',',':'))))

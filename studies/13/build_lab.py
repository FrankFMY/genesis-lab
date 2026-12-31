from model import *
db={key:{u:load(name+'.json')[u]for u in ('P','M')}for key,name in [('a','pair13'),('b','rewrite'),('c','selected')]}
db['c']['labels']=load('selected.json')['labels']
Path('Genesis-13-Lab.html').write_text(Path('lab.in').read_text().replace('__DATA__',json.dumps(db,separators=(',',':'))))

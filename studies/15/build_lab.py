from common import *
prob={k['m']+'_'+k['k']:float(Fraction(k['success'])) for k in read('queries')}
data=dict(laws=[list(rule(i))for i in select()],prob=prob)
(root/'Genesis-15-Lab.html').write_text((root/'lab.in').read_text().replace('__DATA__',json.dumps(data,separators=(',',':'))))

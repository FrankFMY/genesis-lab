import csv
rows=[{k:int(v) for k,v in r.items()} for r in csv.DictReader(open('results/scan.csv'))]
for task in [0,1]:
 for subset in ['main','extra']:
    a=[r for r in rows if r['task']==task and (subset=='extra' or r['r']==r['l']==2)]
    print(task,subset)
    for k in ['cold1','warm1','warm2','warm4','cold8','warm8','warmever']:
        b=sorted([r for r in a if r[k]],key=lambda r:-r[k])
        print(k,sum(r[k] for r in b),len(b),[(r['rule'],r['r'],r['l'],r[k]) for r in b[:4]])

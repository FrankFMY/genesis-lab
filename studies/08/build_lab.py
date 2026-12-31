from pathlib import Path
import csv,json
rows=list(csv.DictReader(open("processes.csv")))
data=dict(tables=[[r['law'],int(r['no_first']),r['answers']] for r in rows],sky=json.load(open('sky.json'))['main'],
          hist=[[int(r['axis_count']),int(r['search_count'])] for r in csv.DictReader(open('sky_hist.csv'))])
Path('Genesis-8-Lab.html').write_text(Path('lab.in').read_text().replace('__DATA__',json.dumps(data,separators=(',',':'))))

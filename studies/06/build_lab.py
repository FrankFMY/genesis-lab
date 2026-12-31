from pathlib import Path
import json,csv
with open('laws.csv') as f: laws=[[int(c) for c in r['law']] for r in csv.DictReader(f)]
assert laws[698]==[0,2,4,2,1,1,4,0] and len(laws)==744
Path('Genesis-6-Lab.html').write_text(Path('lab.in').read_text().replace('DATA_LAWS',json.dumps(laws,separators=(',',':'))))

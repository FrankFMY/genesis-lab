from pathlib import Path
import csv
from fractions import Fraction as F

HERE=Path(__file__).resolve().parent
DATA=HERE/'results'

def save(name,rows):
    rows=list(rows)
    with (DATA/(name+'.csv')).open('w',newline='') as f:
        out=csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        out.writeheader()
        out.writerows(rows)

def read(name):
    with (DATA/(name+'.csv')).open() as f:
        return list(csv.DictReader(f))

def dec(x):return '%.10f'%float(x)

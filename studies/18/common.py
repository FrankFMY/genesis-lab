"""Study 18. Small CSV helpers and the noiseless interface."""
from pathlib import Path
from fractions import Fraction as F
import csv

HERE=Path(__file__).resolve().parent
DATA=HERE/'results'

def save(name,rows):
    rows=list(rows)
    DATA.mkdir(exist_ok=True)
    with (DATA/(name+'.csv')).open('w',newline='') as f:
        out=csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        out.writeheader()
        out.writerows(rows)

def read(name):
    with (DATA/(name+'.csv')).open() as f:
        return list(csv.DictReader(f))

def bit(table,i):
    return table>>i & 1

def address(g,x,u):
    return bit(g,2*x+u)

def write(w,x,u,y):
    return bit(w,4*x+2*u+y)

def put(q,i,v):
    # Ternary digit zero means unwritten. Digits 1 and 2 hold bits 0 and 1.
    unit=3**i
    return q+(1+v-q//unit%3)*unit

def step(g,w,q,x,d,b,h):
    u=x^d
    y=b^(u if h else x)
    return put(q,address(g,x,u),write(w,x,u,y))

def declared(p):
    return '%.12f'%float(p)

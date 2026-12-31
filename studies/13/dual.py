from model import *
from coded import *
import random
def generate():
    for a,b in product(range(4),repeat=2):
        if a//2==b//2:continue
        labels={(1,0):a,(1,1):b,(2,1):reflect(a),(2,0):reflect(b)}
        for prior in (1,2):
            for l,k,r in product((1,2),repeat=3):
                if l==k==r:continue
                for toward in (1,2):
                    P=[[0]*4 for _ in range(5)];M=[[0]*5 for _ in range(5)]
                    for (g,w),h in labels.items():
                        first=prior if g==1 else 3-prior
                        P[h]=[0 if g==q else route(first if q^g==3 else q^g,w)for q in range(4)]
                        M[h]=[h]+[labels[g,int(cmd!=effect)]for cmd,effect in product((1,2),repeat=2)]
                    P[4]=[l,k,k,r];M[4]=[4]+[labels[e if toward==1 else 3-e,int(cmd!=e)]for cmd,e in product((1,2),repeat=2)]
                    yield dict(P=P,M=M,priority=prior,align=toward==1,merge=l!=r,labels=[a,b,reflect(b),reflect(a)])
def test(model):
    P,M=model['P'],model['M']
    labels=model['labels']
    def tag(g,m):return labels[2*(g-1)+m]
    def goal(h):return labels.index(h)//2+1
    assert len(set(labels))==4
    for q,h in product(range(4),range(5)):
        assert P[h][q]==P[reflect(h)][flip(q)]
        assert reflect(M[h][0])==M[reflect(h)][0]
        for j in (1,2,3,4):assert reflect(M[h][j])==M[reflect(h)][j+(1 if j%2 else -1)]
    for m in (0,1):
        outcomes={}
        for q in range(4):
            x,h,cmd,e=move(q,4,m,P,M);g=goal(h)
            assert cmd and h==tag(g,m)
            outcomes[q]=(g,x)
            assert g==(e if model['align'] else 3-e)
            for _ in range(2):x,h,_,_=move(x,h,m,P,M)
            assert (x,h)==(g,tag(g,m))
        assert len(set(g for g,x in outcomes.values()))==2
        assert model['merge']==any(g!=k and x==y for (g,x),(k,y)in combinations(outcomes.values(),2))
    for g,m,real,q in product((1,2),(0,1),(0,1),range(4)):
        h0=tag(g,m);x,h,c,e=move(q,h0,real,P,M)
        if q==g:assert (q,h0,0,0)==(x,h,c,e);continue
        assert c!=0 and h==tag(g,real)
        target=model['priority'] if g==1 else 3-model['priority']
        if real==m:assert e==(target if q^g==3 else q^g)
        for _ in range(2):x,h,_,_=move(x,h,real,P,M)
        assert x==g and h==tag(g,real)
def main():
    rows=[];items=[]
    for i,world in enumerate(generate()):
        test(world);items.append(world)
        rows.append(dict(index=i,P=number(world['P'],3),M=number(world['M'],5),merge=int(world['merge']),first=world['priority'],align=int(world['align']),neutral=''.join(map(str,world['P'][4]))))
    assert len({(r['P'],r['M'])for r in rows})==len(rows)
    write('dual.csv',rows)
    # Choose uniformly from the merging examples. Conditional sample, not a population frequency.
    ix=random.Random(3732438999).choice([r['index']for r in rows if r['merge']])
    select=dict(index=ix,**items[ix]);save('selected.json',select)
    print(len(rows),sum(r['merge'] for r in rows),3**11*5**12,select)
if __name__=='__main__':main()

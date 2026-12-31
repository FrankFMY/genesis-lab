"""Cross-check all families of evidence without compiling the scans."""
from common import *
def verify():
    assert __debug__
    assert select()==[4762177,4631620]
    x=read('screen');y=read('independent')
    assert len(x)==len(y)==36
    for a,b in zip(x,y):
        assert {k:a[k] for k in b}==b
        assert int(a['considered'])==sum(int(a[k]) for k in ('evenSignal','oddSignal','failedHere'))
        n,base=int(a['n']),a['base']
        if n in [6,12,20]:
            dist=Counter(q['evenSignal'] for q in read('b'+base+'_n'+str(n)))
            assert [dist[str(v)]for v in [1,0]]==[int(a[k])for k in ('evenSignal','oddSignal')]
    assert len(read('survivors'))==5126 and len(read('templates'))==810
    for row in read('templates'):
        assert all(x=='*' or int(x)==t for x,t in zip(row['template'],rule(int(row['id']))))
    for key,path in load('waves').items():
        i,n=map(int,key.split('_')); t=orbit(i,n)
        assert t['path']==path and t['stable']==int(n%2==select().index(i))
    for v in read('orbit'):
        if v['b']=='2'and v['n']=='3':
            u=orbit(int(v['id']),6,2)['stable']
            assert u<0 or int(v['stable'])<0 or u==int(v['stable'])
    assert len(read('worlds'))==4096
    for w in read('worlds'):
        pick='='if w['initial']=='0'else w['seenSide']if w['id']=='4762177'else ('L' if w['seenSide']=='R'else 'R')
        assert w['chosen']==pick
        if pick!='=':assert int(w['available'])==int(w['m'])-(pick!=w['trueSide'])
    for row in read('cue'):
        n=int(row['n'])
        assert int(row['extra'])==(n//2-1 if row['id']=='4762177'else n//2 if row['panels']=='1'else n-1)
    for row in read('faults'):
        assert int(row['N'])==sum(int(row[k])for k in ('same','flipped','unsettled','limit'))
        assert row['limit']=='0'
    for row in read('free'):
        i,n,k,N,s,v,u,l=map(int,row.values());assert N==s+v and u==l==0
        if i==4762177:
            # Choose a marked one, distribute pairs of zeros among k gaps, then unmark.
            empty=1 if k==0 else 0 if (n-k)%2 else n*comb((n-k)//2+k-1,k-1)//k
            assert v==empty
        else:
            assert v==(1 if k==0 else 0 if n%2 else 2*comb(n//2,k))
    for row in read('queries'):
        m,k=int(row['m']),int(row['k'])
        p=Fraction(row['success'])
        assert (p==Fraction(1,2))==(k<m) and (p==1)==(k>=2*m-1)
        if k==m:assert p==Fraction(1,2)+Fraction(2**(m-1),comb(2*m,m))
    for row in read('critical'):
        assert int(row['two'])-int(row['one'])==int(row['delta'])
    for row in read('probes'):
        n,t=int(row['n']),int(row['t'])
        assert Fraction(row['P'])==(0 if n%2 else (1-Fraction(2,2**t))**n)
    for row in read('noise'):
        m,q=int(row['m']),int(row['panels']);e=Fraction(row['noise'])
        assert Fraction(row['success'])==e/m+(1-e)*(1-Fraction(q-1,2*m))
    for row in read('confound'):
        assert row['passiveReal']==row['passiveGhost']
        assert Fraction(row['doGhost'])==Fraction(1,2*int(row['m']))
    for row in read('intervene'):
        assert Fraction(row['accuracy'])==1-Fraction(1,2*int(row['m'])**int(row['h']))
    mix=read('mixtures');assert len(mix)==3286
    for row in mix:
        a,b=[tuple(map(int,row[x].split('+'))) for x in ('A','B')]
        n=int(row['n']);assert sum(a)==sum(b)==n
        for t,x in [(a,'ma'),(b,'mb')]:
            assert 2*int(row[x])==n-sum(u%2 for u in t)
        assert sum(Fraction(row[x])for x in ('left','right','tie'))==1
    for row in read('transfer'):
        block=[r for r in mix if (r['ma']==r['mb'])==bool(int(row['equalM'])) and row['n'] in (r['n'],'all')]
        assert len(block)==int(row['count'])
        for k in ('left','right','tie'):assert Fraction(row[k])==sum(Fraction(x[k]) for x in block)/len(block)
    print('Two scans, dynamics, access conditions, control measures and exact query tables agree.')
if __name__=='__main__':verify()

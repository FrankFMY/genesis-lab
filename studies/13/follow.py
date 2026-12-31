from model import *
from coded import *
def decode(r):
    pp=digits(r['policy'],3,11)
    P=[pp[:4],None,pp[4:8],None,[pp[8],pp[9],pp[9],pp[10]]]
    for h in (1,3):P[h]=[P[h-1][flip(i)]for i in range(4)]
    z=digits(r['memory'],5,10)
    assert z[8:]==[r['L'],r['R']]
    M=[]
    for h in range(5):
        a,b=z[2*h:2*h+2];u=reflect(h)
        M.append([h,a,reflect(z[2*u]),reflect(z[2*u+1]),b])
    return P,M
def sample():
    return [dict(stream=k,**r)for k in range(2) for r in read('D%d.csv'%k)if r['restore']==12]
def analyze(P,M,check=False):
    # Return destinations for every possible full initial state, wiring zero.
    trans=[4*M[h][[0,1,4][a]]+(q^a)for h,row in enumerate(P)for q,a in enumerate(row)]
    destiny=[]
    for v in range(20):
        x=v
        for t in range(9):
            y=trans[x]
            if y==x:break
            x=y
        destiny.append((x if trans[x]==x else -1,t if y==x and trans[x]==x else 99))
    roots=[destiny[16][0],destiny[19][0]];roots.sort(key=lambda i:i%4)
    home=[v//4 for v in roots];assert [v%4 for v in roots]==[1,2]
    assert all(destiny[q+4*h][0]==v and destiny[q+4*h][1]<=8 for h,v in zip(home,roots)for q in range(4))
    if check:assert home==[0,2]
    # Which memory states guarantee a unique settled mode for all four q? Use the entire orbit.
    basins={}
    for h in range(5):
        dest=set()
        for v in range(h*4,h*4+4):
            x=v
            for _ in range(20):
                if trans[x]==x:break
                x=trans[x]
            dest.add(x if trans[x]==x else -1)
        if len(dest)==1 and next(iter(dest))in roots:basins[h]=roots.index(next(iter(dest)))
    aftertwo=0;single=0;arrive=0;switch=0;mask=0;contrast=0
    shortest=[]
    for i,x in enumerate(roots):
        pairs=[]
        for j in (1,2):
            k=1<<(i*2+j-1)
            u=trans[x^j];v=trans[u^j]
            if basins.get(u//4)==1-i:single|=k
            if basins.get(v//4)==1-i:aftertwo|=k
            if basins.get(u//4)==i and basins.get(v//4)==1-i:switch|=k
            if v==roots[1-i]:arrive|=k
            pairs.append(basins.get(v//4,-1))
        if set(pairs)=={0,1}:contrast+=1
        avail={x//4};d=0
        while not any(basins.get(v)==1-i for v in avail):
            more=avail.union({z//4 for h in avail for z in trans[4*h:4*h+4]})
            if len(more)==len(avail):d=9;break
            d+=1;avail=more
        shortest.append(d)
    robust=all(P[v//4][v%4^a]==a for v in roots for a in (1,2))
    prior=P[home[0]][2] and P[home[0]][2]==3-P[home[1]][1]
    transOK=bool(robust and prior)
    if check:assert transOK
    if transOK:
        for i,v in enumerate(roots):
            h=v//4
            for a in (1,2):
                transOK&=M[h][1 if a==1 else 4]==h and M[h][2 if a==1 else 3]==reflect(home[1-i])
    return dict(x=home[0],y=home[1],single=single,two=aftertwo,clear=switch,arrive=arrive,contrast=contrast,min1=shortest[0],min2=shortest[1],transfer=int(transOK))
def main():
    a=[];b=[];full=[];sampleinfo=[]
    for ix,r in enumerate(read('quick.csv')):
        P,M=decode(r)
        z=analyze(P,M,True);a.append(dict(ix=ix,**z))
        if z['transfer']:
            full.append(dict(**r,**z))
            assert z['min1']==z['min2']==9
    for i,r in enumerate(sample()):
        P,M=table(r['P'],3,4,5),table(r['M'],5,5,5)
        z=analyze(P,M);b.append(dict(ix=i,**r,**z))
    write('follow.csv',a);write('observed.csv',b);write('transfer.csv',full)
    for arr in(a,b):
        print(len(arr),Counter((r['min1'],r['min2'])for r in arr))
        for key in ('single','two','clear','arrive','contrast','transfer'):
            print(key,sum(bool(v[key])for v in arr))
        print('both changes',sum(0<v['min1']<9 and 0<v['min2']<9 for v in arr))
        print('example',next((r for r in arr if r['clear']and r['contrast']),None))
    print('full',len(full))
if __name__=='__main__':main()

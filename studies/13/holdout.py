from joint import *
def verify(P,M,r):
    tabs,settled=bind(P,M)
    count=0;bad=0;visible=0;near=0
    for m in (0,1):
        advance=lambda v:move(v[0],v[1],m,P,M)[:2]
        homes=[]
        for start,k in [(0,'u'),(3,'v')]:
            z=history((start,4),advance,8)[-1];g,h=z
            assert advance(z)==z and 4*h+g==r[k+str(m)]
            homes.append(g)
            for bit in (1,2,3):
                x=g^bit,h
                if history(x,advance,8)[-1]!=z:continue
                count+=1
                if bit==3:continue
                y=advance(x);near+=y[0]==g
                if y[0]!=3-g:continue
                alt=move(x[0],x[1],m,P,M,route(bit,m))[:2]
                assert alt[0]==g
                _,cy,_=orbit(alt,advance,21);assert cy
                bad+=int(z not in cy);visible+=int(all(v[0]!=g for v in cy))
        assert set(homes)=={1,2}
    assert [count,bad,visible,near]==[12,r['detour'],r['visible'],r['near']]
    return tabs,settled
def test_case(key):
    out=[]
    for r in read(key+'.csv'):
        if r['restore']!=12:continue
        P,M=table(r['P'],3,4,5),table(r['M'],5,5,5)
        v=verify(P,M,r)
        seen=[]
        for m,n,s in [(0,1,3),(0,1,0),(1,0,3),(1,0,0)]:
            k,_=trace(v,m,n,s)
            assert k[0]
            seen.append(int(bool(k[4])))
        out.append(dict(stream=key,**r,main=int(bool(seen[0] and r['visible'])),strong=int(bool(all(seen) and r['visible'])),joint=sum(seen)))
    return out
if __name__=='__main__':
    combined=[];summary=[]
    for name in ['D0','D1','J0','J1']:
        a=test_case(name);combined+=a
        x=dict(stream=name,N=read(name+'_stats.csv')[0]['N'],stable=len(a),visible=sum(bool(r['visible']) for r in a),joint=sum(bool(r['joint']) for r in a),main=sum(r['main'] for r in a),strong=sum(r['strong'] for r in a))
        summary.append(x);print(x)
    write('holdout.csv',combined);write('confirm.csv',summary)

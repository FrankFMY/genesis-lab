from forks import *
def analyze():
    data=[]
    for r in read('forks.csv'):
        f,g=r['f'],r['g']
        if not data or data[-1]['f']!=f or data[-1]['g']!=g:
            lut=make(f,g);end=lut
            for _ in range(12):end=end[end]
        sa,za,sb,zb=[r[k] for k in ('sa','za','sb','zb')]
        a=sa+64*za;b=sb+64*zb
        ba=(end==a)&((grid&63)!=sa)&((grid&63)!=sb)&((grid>>6)!=za)&((grid>>6)!=zb)
        bb=(end==b)&((grid&63)!=sa)&((grid&63)!=sb)&((grid>>6)!=za)&((grid>>6)!=zb)
        ia=np.flatnonzero(ba);ib=np.flatnonzero(bb)
        adjacent=any(bb[ia^(1<<j)].any() for j in range(6))
        neutral=any(bb[ia[ia<64]^(1<<j)].any() for j in range(6))
        common=[sa^1<<j for j in range(6) if (sa^sb)>>j&1]
        z=Counter();status=[]
        for s in common:
            def trial(x,y):
                step=int(lut[s|(x&~63)])
                other=int(lut[s|(y&~63)])
                swapped=(step&~63)|(other&63)
                alt=(other&~63)|(step&63)
                fail=end[swapped]!=x
                gap=((step^x)&M).bit_count()-((swapped^x)&M).bit_count()
                return bool(fail),gap,int(end[swapped]),bool(end[alt]!=x),step,swapped
            p=trial(a,b);q=trial(b,a)
            status.append([s,p,q]);z['bilateral']+=p[0] and q[0]
            z['sacrifice']+=int(p[0] and p[1]>0)+int(q[0] and q[1]>0)
            z['bothworse']+=p[0] and q[0] and p[1]>0 and q[1]>0
            z['equal']+=p[0] and q[0] and p[1]==q[1]==0
            z['flipgoal']+=p[2]==b and q[2]==a
            z['swapsensor']+=p[3] and q[3]
            # all 64 possible input words for f, from one common visible picture
            choices=lut[s+64*np.arange(64)]&M;possible=[]
            for x in (a,b):
                nxt=lut[s|(x&~63)]&~M
                possible.append(end[choices|nxt]==x)
            z['disjoint']+=not (possible[0]&possible[1]).any()
            z['output_diff']+=int((p[4]&63)!=(q[4]&63))
        data.append(dict(**r,adjacent=int(adjacent),zero_near=int(neutral),**{k:int(z[k]) for k in ['bilateral','disjoint','sacrifice','bothworse','equal','flipgoal','swapsensor','output_diff']}))
    write('agency.csv',data)
    for k in ('bilateral','disjoint','sacrifice','bothworse','equal','flipgoal','swapsensor','output_diff','adjacent','zero_near'):
        print(k,Counter(r[k] for r in data))
    for k in ['disjoint','sacrifice','bilateral']:
        print(k,sorted(data,key=lambda r:(-r[k],-r['distinct'],-r['z0'],-r['adjacent'],-r['hidden_robust']))[0])
if __name__=='__main__':analyze()

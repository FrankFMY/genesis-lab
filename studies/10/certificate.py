from branching import *
SCALE=10**10
def rounded_step(v,dest,K,up=True):
    # q=E[v(child)] in scaled units, rounded upward. For 1-(1-q)^K,
    # (1-q)^K is rounded DOWN after every multiply. Use integers throughout.
    m=65536
    q=(v[dest].sum(0)+(47 if up else 0))//48
    if K==1:return q
    a=SCALE-q
    # floor(a*b/SCALE) without overflow using two limbs of base 10^5
    def mul(a,b):
        aa,ab=np.divmod(a,100000); ba,bb=np.divmod(b,100000)
        return aa*ba+((aa*bb+ba*ab)*100000+ab*bb+(0 if up else SCALE-1))//SCALE
    b=a
    for _ in range(K-1):b=mul(a,b)
    return SCALE-b
def test_lower(v,dest,K):
    T=48*SCALE
    q=v[dest].sum(0)
    # exact inequality v/SCALE <= 1 - ((48*SCALE - q)/(48*SCALE))^K
    bad=[]
    for i,b in enumerate(q.tolist()):
        if (SCALE-int(v[i]))*T**K < SCALE*(T-b)**K:bad.append(i)
    return bad
def certificate():
    rows=[];uprows=[]
    for mode,r,dest in connections():
        K=5 if r==1 else 2
        scale=10**15
        v=np.r_[np.full(65536,scale,dtype='int64'),np.int64(0)]
        steps=16 if r==1 else 3
        for t in range(steps):
            v[:-1]=(v[dest].sum(0)+47)//48
        mx=int(v.max())
        assert mx*(K-1)**steps<scale
        v=np.r_[np.full(65536,SCALE,dtype='int64'),np.int64(0)]
        rounds=(230 if mode=='fixed' else 410) if K==5 else 65
        for t in range(1,rounds+1):
            v[:-1]=rounded_step(v,dest,K)
            if t in [1,2,4,8,16,32,60,150,rounds]:
                uprows.append(dict(mode=mode,sites=r,K=K,t=t,upper_sum=int(v.sum())))
        for decrease in (1,100,10000,100000,1000000,5000000,9000000):
            lower=v*(10000000-decrease)//10000000
            if not test_lower(lower,dest,K):break
        assert not test_lower(lower,dest,K) and lower.sum()>0
        # A monotone improvement, always rounded down, never decreasing a coordinate.
        for _ in range(rounds):
            if (v.sum()-lower.sum())<60000000:break
            lower[:-1]=np.maximum(lower[:-1],rounded_step(lower,dest,K,False))
        assert not test_lower(lower,dest,K) and np.all(lower<=v)
        # The supplied vectors are 65536 signed little-endian 64-bit integers.
        name=f'lower_{mode}_{r}.i64'
        lower[:-1].astype('<i8').tofile(OUT/name)
        result=dict(mode=mode,sites=r,critical_K=K,subcritical_block=steps,max_path_upper_1e15=mx,
                    upper_generation=t,lower_sum=int(lower.sum()),upper_sum=int(v.sum()),denominator=65536*SCALE,
                    lower=float(lower.sum()/(65536*SCALE)),upper=float(v.sum()/(65536*SCALE)))
        print(result,flush=True)
        rows.append(result)
    write('bounds_probability.csv',rows)
    write('finite_upper.csv',uprows)
    return rows
if __name__=='__main__':certificate()

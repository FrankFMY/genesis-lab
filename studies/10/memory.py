from world import OUT,write,rot,step90,evolve90,Counter,math,bitstring
from cycles import gf2rank
def record(word,start=0,ports=1):
    x=start
    for i in range(16):
        x=step90(x,48)^(((word>>i)&1)*ports)
    return x
def test():
    # A acts on a 48-bit vector. All operations in the binary field.
    def A(x):return rot(x,16,48)^rot(x,-16,48)
    ports=1+(1<<16)+(1<<32)
    signals=[record(1<<j) for j in range(16)]
    proj=[A(x) for x in signals]
    assert gf2rank(proj)==16
    base=[A(1<<j) for j in range(48)]
    assert gf2rank(base)==32 and gf2rank(base+proj)==32
    # Slot 16-a is the leading edge for a=0,...,15. Decode in descending age.
    def decode(v):
        word=0
        for j in range(16):
            if (v>>(j+1))&1:
                word|=1<<j
                v^=proj[j]
        assert v==0
        return word
    after={};initial=set();triple=set();periods=Counter()
    nclosed=nclosed3=nclosed32=0
    unique=[]
    for word in range(65536):
        w=record(word);initial.add(w)
        v=A(w);assert evolve90(w,16,48)==v and A(v)==v
        after[v]=word
        assert decode(v)==word
        nclosed+=v==0
        # The net record for one block is w, for two identical blocks w + Aw.
        # A witness for each 32-step closure is x = w + Aw.
        z=w^v
        assert A(z)==0 and record(word,record(word,z))==z
        nclosed32+=1
        tw=record(word,0,ports);triple.add(tw)
        assert tw==z and record(word,tw,ports)==tw
        nclosed3+=A(tw)==0
        assert step90(v,48)==A(record(rot(word,-1,16)))
        d=next(k for k in (1,2,4,8,16) if rot(word,k,16)==word)
        periods[d]+=1
    assert len(initial)==len(after)==65536
    orbits=sum(c//d for d,c in periods.items())
    # Generalization to sizes 3B and duration B. Matrix ranks by evolution.
    for B in (1,2,4,8,16,32,64,128):
        m=B*3
        cols=[evolve90(1,B+a,m) for a in range(B)]
        rank=gf2rank(cols)
        block=(1<<B)-1
        assert gf2rank([x&block for x in cols])==B-1
        assert rank==B==gf2rank([x&(block<<1) for x in cols]) and all(evolve90(v,B,m)==v for v in cols)
        unique.append(dict(B=B,width=m,full=rank,from_zero=gf2rank([x&block for x in cols]),from_one=gf2rank([x&(block<<1) for x in cols])))
    write('memory_ranks.csv',unique)
    w=26156;v=record(w)
    traces=[]
    for t in range(49):
        traces.append(dict(wait=t,snapshot=bitstring(v,48)))
        v=step90(v,48)
    write('memory_snapshots.csv',traces)
    result=dict(single_distinct=len(initial),single_stable=len(after),single16=nclosed,
                triple_distinct=len(triple),triple_stable=1,triple16=nclosed3,double32=nclosed32,
                periods=periods,classes=orbits,blind_MAP=orbits/65536,
                mutual_bits=16-sum(c*math.log2(d) for d,c in periods.items())/65536)
    return result
if __name__=='__main__':
    import json
    a=test()
    print(a)
    (OUT/'memory.json').write_text(json.dumps(a,indent=2)+'\n')

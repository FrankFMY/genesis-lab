"""Recompute the two additional experiments with bit-sliced arrays in direct site coordinates."""
import csv,json
import numpy as np
from pathlib import Path
out=Path(__file__).parent/'results'
def tab(name):return list(csv.DictReader((out/(name+'.csv')).open()))
def evolve(a):return np.roll(a,1,axis=1)^np.roll(a,-1,axis=1)
def block(a,source=None,k=16,ports=(0,)):
    for i in range(k):
        a=evolve(a)
        if source is not None:
            for j in ports:a[:,j]^=source[:,i]
    return a
def key(a):return np.packbits(a,axis=1,bitorder='little').reshape(len(a),-1)
def different(a):return len({v.tobytes() for v in key(a)})
def check():
    words=((np.arange(65536)[:,None]>>np.arange(16))&1).astype('uint8')
    empty=np.zeros((len(words),48),dtype='uint8')
    saved=json.loads((out/'memory.json').read_text())
    w=block(empty,words);v=block(w)
    assert different(w)==different(v)==different(v[:,1:17])==65536
    assert different(v[:,:16])==32768
    assert np.array_equal(block(v),v)
    assert np.count_nonzero(~v.any(axis=1))==saved['single16']==1
    same=block(empty,words,ports=(0,16,32))
    assert np.array_equal(same,v^w)
    assert different(same)==saved['triple_distinct'] and not block(same).any()
    assert np.array_equal(block(block(same,words),words),same)
    assert np.array_equal(evolve(v),block(block(empty,np.roll(words,-1,axis=1))))
    assert sum(2**__import__('math').gcd(k,16) for k in range(16))//16==saved['classes']
    # Directly sample the centre bit of every parent at all sites, without simulating the receiver.
    # The receiver has period 32 iff the observed word is nonzero (independently checked above).
    a=np.concatenate((words*0,words,words),axis=1)
    active=a.copy()
    for _ in range(15):
        a=evolve(a)
        active|=a
    for r in tab('coupled'):
        assert int(active[:,int(r['j'])].sum())==int(r['32'])
        assert int(r['1'])==1 and int(r['16'])==65535-int(r['32'])
    # Replay the concrete pair trajectories and check the first repeat, without period assumptions.
    cases=tab('pair_trace')
    for s in ['cycle','single']:
        for c in ['off','one','three']:
            seq=[r for r in cases if r['start']==s and r['link']==c]
            p=words[[26156]]
            x=np.concatenate((p*0,p,p) if s=='cycle' else (p,p*0,p*0),axis=1)
            y=x*0
            prefix=set()
            for r in seq:
                xword=''.join(map(str,x[0]));yword=''.join(map(str,y[0]))
                assert (xword,yword)==(r['x'],r['y']) and (xword,yword) not in prefix
                prefix.add((xword,yword))
                y=evolve(y)
                if c=='one':y[0,0]^=x[0,0]
                if c=='three':y[0,[0,16,32]]^=x[0,0]
                x=evolve(x)
            ret=seq[-32 if c=='one' else -16]
            assert ''.join(map(str,x[0]))==ret['x'] and ''.join(map(str,y[0]))==ret['y']
    print('Memory: 65536 drives and 3145728 parent traces verified, all 6 paired controls replayed')
if __name__=='__main__':check()

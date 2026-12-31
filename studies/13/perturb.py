"""Restart the joint dynamics after an intervention on its final allocation."""
from schedule import transitions,rest,bind,trace,decode,read,write,table,Counter
def assess(P,M,start,code):
    x=start;seen={}
    while x not in seen:
        if rest(P,M,0,1,x):return x,len(seen),0
        seen[x]=len(seen)
        for t in code:x=transitions(P,M,0,1,x)[int(t)]
    return x,seen[x],len(seen)-seen[x]
def probes(P,M,label,index):
    tabs,sett=bind(P,M)
    assert trace((tabs,sett),0,1,3)[0][4]
    target,_,c=assess(P,M,(3,4,4),'01')
    g,a,b=target
    assert c==0 and g in (1,2)
    for i in [1,2,3]:
        q=g^i
        # Both, if isolated, return to their own full point.
        assert sett[0][0][q+4*a]==g+4*a and sett[1][0][(3^q)+4*b]==(3^g)+4*b
        for name,code in [('AB','01'),('BA','10'),('AABB','0011'),('sync','2')]:
            z,t,c=assess(P,M,(q,a,b),code)
            yield dict(group=label,ix=index,mask=i,order=name,g=g,hA=a,hB=b,back=int(target==z and not c),step=t,period=c,q=z[0],a=z[1],b=z[2])
def main():
    rows=[]
    for r in read('holdout.csv',False):
        if int(r['main']):
            rows+=list(probes(table(int(r['P']),3,4,5),table(int(r['M']),5,5,5),r['stream'],r['batch']+'-'+r['trial']))
    quick=read('quick.csv')
    for r in read('joint.csv'):
        if r['sync']==0 and r['conflict_strict']&8:rows+=list(probes(*decode(quick[r['ix']]),'H',r['ix']))
    write('perturb.csv',rows)
    for group in ('H','J'):
        subset=[r for r in rows if (r['group']=='H')==(group=='H')]
        print(group,Counter((r['order'],r['back'],r['period']>0)for r in subset))
        for order in ['AB','BA','AABB','sync']:
            passes=Counter((r['group'],r['ix'])for r in subset if r['order']==order and r['back'])
            print(order,Counter(passes.values()),list(passes.items())[:4]if group=='J'else '')
if __name__=='__main__':main()

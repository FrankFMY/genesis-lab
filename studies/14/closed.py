from race import choose,clocks
from basics import *
import subprocess,tempfile,os
E=list(combinations(range(4),2))
def restore(row):return {k:(v if k=='order'else int(v))for k,v in row.items()}
def simulate(order,mask,seed,r,s):
    # Independent state representation. Evaluate all ten physical steps.
    cold=(0,)*4
    h=cold if seed<0 else run(cold,pulse(seed%4,2+seed//4,10),r,s)
    seen={};path=[]
    while (h,len(path)%6)not in seen:
        now=len(path);j=now%6;seen[h,j]=now
        a,b=E[int(order[j])];phase=2+(mask>>j&1)
        w=choose(r,h,a,b)
        nxt=h if w==None else run(h,pulse(w,phase,10),r,s)
        rev=len(set(h))==4 and w!=None and all(choose(r,h,w,i)==w and choose(r,nxt,w,i)==i for i in range(4)if i!=w)
        path.append(dict(t=now,h=h,menu=(a,b),phase=phase,winner=w,after=nxt,strict=len(set(h))==4,rev=rev))
        h=nxt
    y=seen[h,len(path)%6]
    return path,y
def check(row,r,s):
    w=restore(row)
    path,y=simulate(w['order'],w['mask'],w['seed'],r,s)
    v=[y,len(path)-y,next((i['t']for i in path if i['strict']),-1),next((i['t']for i in path if i['rev']),-1),sum(i['strict']for i in path[y:]),sum(i['rev']for i in path[y:]),sum(i['winner']!=None for i in path[y:]),sum(i['strict']for i in path)]
    assert v==[w[k]for k in list(row)[3:]],(v,w)
    return dict(config=w,path=path)
def main():
    v=load('timer');r=v['r'];s=v['s']
    with tempfile.TemporaryDirectory()as d:
        path=d+'/closed'
        subprocess.run([os.environ.get('CXX','g++'),'-O3','-std=c++17','closed.cpp','-o',path],check=True)
        subprocess.run([path,signature(r),signature(s)],check=True)
    stats=defaultdict(Counter);yes=[];nr=0
    with (RDIR/'closed.csv').open()as f:
        for i,row in enumerate(csv.DictReader(f)):
            d=restore(row);m=d['mask'];w=d['seed']
            groups=['cold']if w==-1 else ['seeded','mix' if 0<m<63 else 'late'if m==63 else 'early','pulse'+str(2+w//4),'delays'+str(m.bit_count())]
            for k in groups:
                c=stats[k];c['N']+=1;c['strict']+=d['firstStrict']>=0;c['flip']+=d['firstReversal']>=0;c['cycleStrict']+=d['cycleStrict']>0;c['cycleFlip']+=d['cycleReversal']>0;c['active']+=d['cycleFired']>0;c['maxPeriod']=max(c['maxPeriod'],d['period']);c['maxTail']=max(c['maxTail'],d['tail'])
            if d['cycleReversal']>0:yes.append(row)
            if i%213==0:check(row,r,s);nr+=1
    print('replications',nr)
    a=[dict(group=k,**c) for k,c in stats.items()];write('autonomy',a);print(*a[:5],sep='\n')
    if yes:
        j=random.Random(SEEDS[2]).choice(yes);print(j);dump('episode',check(j,r,s))
if __name__=='__main__':main()

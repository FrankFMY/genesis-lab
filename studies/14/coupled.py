from closed import *
def both(order,mask,seed,kind,r,s):
    cold=(0,)*4
    h=cold if seed<0 else run(cold,pulse(seed%4,2+seed//4,10),r,s)
    clocks0=[h,cold];seen={};path=[]
    while (*clocks0,len(path)%6)not in seen:
        now=len(path);j=now%6;seen[(*clocks0,j)]=now
        a,b=E[int(order[j])];phase=2+(mask>>j&1)
        w=choose(r,clocks0[j%2],a,b)
        post=list(clocks0);rev=[False,False];phases=[None,None]
        for k in (0,1):
            t=k^(j%2)
            if w==None or k and not kind:continue
            u=clocks0[t];z=phase if k==0 or kind==1 else 5-phase
            phases[t]=z;v=run(u,pulse(w,z,10),r,s);post[t]=v
            rev[k]=len(set(u))==4 and all(choose(r,u,w,i)==w and choose(r,v,w,i)==i for i in range(4)if i!=w)
        path.append(dict(t=now,h=clocks0,actor=j%2,menu=(a,b),phase=phases,winner=w,after=post,strict=any(len(set(u))==4 for u in clocks0),active=rev[0],passive=rev[1]))
        clocks0=post
    y=seen[(*clocks0,len(path)%6)]
    return path,y
def test2(row,r,s):
    w=restore(row)
    path,y=both(w['order'],w['mask'],w['seed'],w['variant'],r,s)
    v=[y,len(path)-y]+[next((i['t']for i in path if i[key]),-1)for key in ('active','passive')]+[sum(i[key]for i in path[u:])for u in (0,y)for key in ('active','passive')]+[sum(i['winner']!=None for i in path[y:])]+[sum(i['strict']for i in path[u:]) for u in (0,y)]
    assert v==[w[k]for k in list(row)[4:]],(v,w)
    return dict(config=w,path=path)
def main():
    v=load('timer');r=v['r'];s=v['s']
    with tempfile.TemporaryDirectory()as d:
        path=d+'/double'
        subprocess.run([os.environ.get('CXX','g++'),'-O3','-std=c++17','double.cpp','-o',path],check=True)
        subprocess.run([path,signature(r),signature(s)],check=True)
    stats=defaultdict(Counter);yes=defaultdict(list);nr=0
    with (RDIR/'coupled.csv').open()as f:
        for i,row in enumerate(csv.DictReader(f)):
            key=row['variant'];w=row['seed'];d=restore(row)
            tags=['cold']if w=='-1'else ['all','early' if d['mask']==0 else 'late'if d['mask']==63 else 'mix']
            for tag in tags:
                c=stats[key,tag];c['N']+=1
                for field in ('anyStrict','loopStrict','active','passive','activeLoop','passiveLoop','liveLoop'):c[field]+=d[field]>0
                c['ever']+=bool(d['active']or d['passive']);c['recurs']+=bool(d['activeLoop']or d['passiveLoop'])
                c['maxPeriod']=max(c['maxPeriod'],d['period']);c['maxTail']=max(c['maxTail'],d['tail'])
            if d['activeLoop']or d['passiveLoop']:yes[key,0 if d['activeLoop']else 1].append(row)
            if i%1773==0:test2(row,r,s);nr+=1
    print('replications',nr)
    a=[dict(variant=k[0],group=k[1],**c) for k,c in stats.items()];write('connections',a);print(*[u for u in a if u['group']=='all'],sep='\n')
    if yes:
        j=random.Random(SEEDS[2]).choice(yes[min(yes)]);print(j);dump('episode',test2(j,r,s))
if __name__=='__main__':main()

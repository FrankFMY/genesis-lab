import csv,random,sys,json
from pathlib import Path
from agent import KEYS,FORMS,learn,WARM
FAM=['stable','step','triple','rare','clock','hybrid']
POL=['random_fixed','random_smart','target_fixed','target_smart','cycle_smart','target_none']
def save(name,rows):
    with open(name+'.csv','w',newline='') as f:csv.writer(f).writerows(rows)
def world(f,s):
    r=random.Random(s)
    base=r.randrange(256)
    t0=r.randint(1,32)
    bad=r.choice([0,r.randint(1,96)])
    source=r.choice(['world','meter'])
    d={'triple':3,'hybrid':1,'rare':6}.get(f,0)
    mask=sum(1<<j for j in r.sample(range(6),d))
    value=mask&r.randrange(64)
    p=r.choice([2,3]) if f in ['clock','hybrid'] else 1
    j=r.randrange(p)
    if f=='stable':source='none'
    spec=(mask,value,p,j)
    truth=0 if f=='stable' else KEYS.index((lookup[spec],source))
    return (base,t0,bad,source,spec,truth)
lookup={v:k for k,v in FORMS.items()}
def execute(w,kind,seed,slots=6,depth=4,mode='standard',mutator=None):
    base,t0,bad,s,(m,v,p,j),truth=w
    bot=learn(kind,seed,slots,depth)
    op,a=next(bot)
    x=0;t=-len(WARM)
    while True:
        if op=='move':
            x=(x*2+a)&127;t+=1
            normal=(base>>(x%8))&1
            changed=int(t>=t0 and s!='none' and x&m==v and t%p==j)
            if mode=='long':changed*=x>>6
            raw=normal^(changed if s=='world' else 0)
            primary=normal^changed^int(t==bad and bad>0)
            reply=primary
        else:
            reply=raw if mode!='shared' else normal^changed
        if mutator:reply=mutator(t,op,reply)
        try:op,a=bot.send(reply)
        except StopIteration as e:
            assert t==96
            return e.value
def schedule(key,num):
    rng=random.Random(key)
    jobs=[]
    for f in FAM:
        for i in range(num):
            s,b=rng.getrandbits(128),rng.getrandbits(128)
            jobs.extend((f,i,s,b,p) for p in POL)
    rng.shuffle(jobs)
    return jobs
def main(stage):
    key=int(Path(stage+'.seed').read_text())
    out=[['family','i','world_seed','bot_seed','policy','time','t0','glitch','source','truth','count','checks','correct','alarm','set_hex']]
    traces={}
    for f,i,s,b,p in schedule(key,4 if stage=='pilot' else 150):
        w=world(f,s)
        rows=execute(w,p,b)
        truth=w[-1]
        assert all((S>>truth)&1 for _,_,_,S,_ in rows)
        for t in (32,64,96):
            a,y,z,S,n=rows[t-1]
            out.append([f,i,s,b,p,t,w[1],w[2],w[3],truth,S.bit_count(),n,int(S==1<<truth),int(not S&1),hex(S)])
        if i==0 and p=='target_smart':
            traces[f]=dict(world=w,rows=[[a,y,z,S.bit_count(),n] for a,y,z,S,n in rows])
    save(stage,out)
    Path(stage+'_traces.json').write_text(json.dumps(traces))
    save('catalog',[['idx','mask','value','phase_mod','phase','source']]+[[i,*FORMS.get(h,(0,0,0,0)),s] for i,(h,s) in enumerate(KEYS)])
if __name__=='__main__':main(sys.argv[1])

from shock import *
from patterns import machine
import random
def curve(g,H=1024,one=.5,repeat=None):
    k=len(g)//2*2
    P=np.zeros((k,k));B=P.copy();R=np.zeros(k)
    for i in range(k):
        for j in (0,1):
            prob=(one if j else 1-one) if repeat is None else (repeat if i%2==j else 1-repeat)
            edge=g[i//2*2+j]
            v=edge//2*2+j
            P[v,i]+=prob
            if edge%2:R[i]+=prob
            else:B[v,i]+=prob
    m=np.zeros(k);m[:2]=.5
    age=np.zeros(k);counts=[0.];total=[0.]
    for _ in range(H):
        counts.append(counts[-1]+R@m)
        age=B@(m+age);m=P@m
        total.append(total[-1]+age.sum())
    return np.array(counts),np.array(total)
def floor24(h,a,b,cap=24):
    # q=a/10000, price b/100, all integers in 1/(1000000*H) units.
    best=[0]*(h+1)
    for t in range(h-1,-1,-1):
        gain=0
        for j in range(1,min(cap,h-t)+1):
            gain=max(gain,100*a*j*(h+1-t-j)-b*(10000*h-a*t)+best[t+j])
        best[t]=gain
    return a*(h+1)/20000-best[0]/(1000000*h)
def main():
    rng=random.Random(int(Path('panelseed').read_text()))
    inp=[]
    for i in range(1200):
        h=rng.randint(64,1024);a=rng.randint(0,500);b=rng.randint(5,45)
        inp.append((i,h,a/10000,b/100,a*(h+1)/20000,floor24(h,a,b)))
    hw=pd.DataFrame(inp,columns=['id','H','q','c','no','lower'])
    h=hw.H.values
    allrows=[]
    for word in ['001100','111111','000110']:
        for env,s,r in [('fair',.5,None),('p40',.4,None),('p60',.6,None),('r25',.5,.25),('r75',.5,.75)]:
            v=hw.copy();u,w=curve(machine(word),1024,s,r)
            assert np.allclose([u[256],w[256]/256],direct(machine(word),one=s,repeat=r),atol=1e-9)
            v['word']=word;v['env']=env
            v['loss']=v.c*u[h]+v.q*w[h]/h
            v['beats24']=((v.lower-v.loss)>1e-9).astype(int)
            v['better']=((v.no-v.loss)>1e-9).astype(int)
            v['worse']=((v.no-v.loss)<-1e-9).astype(int)
            allrows.append(v)
    df=pd.concat(allrows,ignore_index=True)
    df.to_csv('panel.csv',index=False,float_format='%.12f')
    print(df.groupby(['word','env']).agg({'beats24':'sum','better':'sum','worse':'sum','loss':'mean'}).round(6))
    print('all 5',df.groupby(['word','id'])[['beats24','better']].min().groupby('word').sum())
    print('baseline',hw.no.mean(),hw.lower.mean())
    a=df[(df.word=='001100')&(df.env=='fair')].copy()
    print(a.groupby(pd.cut(a.H,[0,128,256,512,1024]),observed=True).agg({'id':'size','beats24':'sum','better':'sum','worse':'sum'}))
if __name__=='__main__':main()

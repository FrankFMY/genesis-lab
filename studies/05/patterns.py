from shock import *
def machine(word):
    gate=[]
    for i,c in enumerate(word):
        edge=1 if i+1==len(word) else 2*(i+1)
        gate+=([edge,0] if c=='0' else [0,edge])
    return gate
def recover(g):
    s=0;word=''
    for i in range(len(g)//2):
        u,v=g[2*s:2*s+2]
        if (u==0)==(v==0):return None
        word+=str(int(not u))
        z=u or v
        if z%2:return word if i==len(g)//2-1 and z==1 else None
        s=z//2
    return None
def main():
    variants=[]
    for chars in product('01',repeat=6):
        w=''.join(chars)
        g=machine(w)
        assert exact(g)==exact(runs(6))
        assert recover(g)==w
        costs=[loss(g,one=x) for x in [.4,.5,.6]]+[loss(g,repeat=x) for x in [.25,.75]]
        variants.append([w,*costs,max(costs),loss(g,one=.35),loss(g,one=.65),loss(g,repeat=.15),loss(g,repeat=.85)])
    df=pd.DataFrame(variants,columns=['word','p40','fair','p60','repeat25','repeat75','worst5','p35','p65','repeat15','repeat85'])
    df.to_csv('patterns.csv',index=False,float_format='%.12f')
    print(df.round(6).sort_values(['worst5','word']).head(8).to_string(index=False))
    print(df.round(6).loc[df.word.isin(['001100','111111','010101','000000'])].to_string(index=False))
    print(df.repeat75.agg(['min','max']))
    z=pd.read_csv('gate_results.csv',dtype={'gate':str})
    for _,row in z[(z.method=='evo')&(z.q==1)&(z.loss1<1.108)].iterrows():
        w=recover(decode(row.gate))
        print(row.rep,row.gate,w)
if __name__=='__main__':main()

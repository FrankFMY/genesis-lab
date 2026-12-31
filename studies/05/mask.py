from combine import *
def main():
    clk,gate=get_parts();rows=[]
    for mask in range(16):
        for delta in (1,2,3):
            a,b,l1=combine(clk,gate,'reuse',q=1.,delta=delta,mask=mask)
            z,e,l0=combine(clk,gate,'reuse',q=0.,delta=delta,mask=mask)
            assert e==0
            rows.append(dict(mask=mask,delta=delta,base=z,checks=a,miss=b,loss0=l0,loss1=l1,loss_mix=.99*l0+.01*l1))
    v=pd.DataFrame(rows);v.to_csv('mask.csv',index=False,float_format='%.12f')
    print(v.pivot(index='mask',columns='delta',values='loss_mix').assign(avg=v.groupby('mask').loss_mix.mean()).round(8).to_string())
    print(v[v['mask'].isin([0,5,10,15])])
if __name__=='__main__':main()

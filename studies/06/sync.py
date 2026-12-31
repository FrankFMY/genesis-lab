from dynamics import *
def search(n=14):
    # Local precomposition closes the catalogue under g(x)=w(f(x)).
    assert {tuple(w[v] for v in m) for w in W for m in maps}==set(W)
    w=np.array(W,dtype=int)
    indices=np.arange(len(W))[:,None]
    root=np.argmax(w==np.arange(8),axis=1).reshape(-1,1)
    init=np.broadcast_to(np.arange(8),w.shape)
    def visit(path,x,h):
        if len(path)==h:
            yield path,int(np.sum(x!=root)),int(np.any(x!=root,axis=1).sum())
        else:
            for i in R:
                if path and path[-1]==i:continue
                yield from visit(path+(i,),step(x,w[indices,x],i),h)
    with open('words.csv','w',newline='') as f:
        out=csv.writer(f);out.writerow(['word','length','failed_starts','failed_laws'])
        for h in range(1,n+1):
            best=10**6;cert=[]
            for path,bad,nf in visit((),init,h):
                word=''.join('ABC'[k] for k in path)
                out.writerow([word,h,bad,nf])
                if bad==0:cert.append(word)
                best=min(best,bad)
            print(h,best,len(cert),cert[:10])
            if cert:return cert
if __name__=='__main__':search()

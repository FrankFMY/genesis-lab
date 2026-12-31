from branching import *
def limits():
    rows=[]
    for mode,r,dest in connections():
        v=np.r_[np.ones(65536),0.]
        w=v.copy();u=v.copy()
        p=(dest!=65536).mean(0)
        for t in range(1,65):
            # Two draws, take the first success. If first draw failed the second still qualifies.
            v[:-1]=v[dest].mean(0)*(2-p)
            w[:-1]=w[dest].mean(0)
            q=u[dest].mean(0)
            u[:-1]=q*(2-q)
            assert np.all(v<=u+1e-12) and np.all(w<=v+1e-12)
            rows.append(dict(mode=mode,sites=r,t=t,twins=float(w[:-1].mean()),one_slot=float(v[:-1].mean()),tree=float(u[:-1].mean())))
    write('resources.csv',rows)
    return [s for s in rows if s['t']==32]
if __name__=='__main__':print(limits())

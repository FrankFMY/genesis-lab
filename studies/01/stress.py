import random,statistics
from collections import Counter
from genesis import draw,trial,save

def run():
    data=[['seed','revisit','block','noise','votes','budget','result','steps','reads','moves','estimate']]
    agg=[['revisit','block','noise','votes','budget','correct','wrong','abstain','exhausted','median_steps']]
    for block,revisit in [(False,False),(True,False),(True,True)]:
        for noise in (.05,.1):
            for votes in (11,21,-5):
                for budget in (8000,20000):
                    costs=[]
                    count=Counter()
                    for i in range(250):
                        seed=880000+i
                        g=draw(12,random.Random(seed))
                        v=trial(g,16,votes,True,noise,100000000+seed,budget=budget,block=block,revisit=revisit)
                        data.append([seed,int(revisit),int(block),noise,votes,budget,*v])
                        costs.append(v[1])
                        count[v[0]]+=1
                    agg.append([int(revisit),int(block),noise,votes,budget,*[count[k] for k in ('correct','wrong','abstain','budget')],statistics.median(costs)])
    save('stress_runs',data)
    save('stress_summary',agg)
if __name__=='__main__':run()

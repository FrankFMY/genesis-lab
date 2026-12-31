from model import *
def show(filename):
 data=[{k:int(v) for k,v in r.items()} for r in rows(filename)]
 for i in [0,1,2]:
    b=[r for r in data if r['task']==i]
    for k in ['cold','warm','cold_forever','warm_forever','cold_repeat','warm_repeat']:
        a=sorted([r for r in b if r[k]],key=lambda r:-r[k])
        print(i,k,len(a),sum(r[k] for r in a),len(set(r['rule'] for r in a)),Counter(r['rule'] for r in a).most_common(8),[tuple(r[j] for j in ('rule','l','o','s','toggle',k,'example')) for r in a[:3]])
if __name__=='__main__':show("feedback_nonzero.csv")

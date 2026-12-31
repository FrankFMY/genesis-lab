def plan(n):
    m=1<<n
    half=m//2
    odd=[x for x in range(m) if x.bit_count()%2]
    even=[x for x in range(m) if x.bit_count()%2==0]
    def roll(row,t):return row[t:]+row[:t]
    w=[]
    for t in range(half):
        w.extend(roll(odd,t));w.extend(roll(even,t))
    w.extend(roll(odd,1-(half%2)))
    return w
def rank(rows):
    a={}
    for v in rows:
        while v:
            t=v.bit_length()
            if t not in a:
                a[t]=v;break
            v^=a[t]
    return len(a)
def verify(n,w):
    m=1<<n;v=1<<m
    reads=[[] for _ in range(m)]
    for x in w:
        reads[x].append(v);v^=1<<x
    rs=[rank(reads[x]+reads[x^(1<<i)]) for x in range(m) for i in range(n) if not x&(1<<i)]
    assert min(rs)==max(rs)==m+1
    return n,m,len(w),len(rs),min(rs)
if __name__=="__main__":
    for n in range(1,9):print(verify(n,plan(n)))
    print(''.join(map(str,plan(3))))

import ctypes as C,os,sys,re
from pathlib import Path
import ctypes.util
def smt(w):
    lines=['(set-option :timeout 60000)','(set-logic QF_UF)']
    def decl(name):
        lines.append(f"(declare-const {name} Bool)");return name
    def add(expr):lines.append(f"(assert {expr})")
    def neg(s):return f'(not {s})'
    def at(x,j):return 'g%d_%d'%(x&~(1<<j),j)
    for i in range(5):
        for x in range(32):
            if not (x>>i&1):decl(at(x,i))
        add(neg(at(0,i)))
    for x in range(32):
        for y in range(x):
            if (x^y).bit_count()>1:add('(or '+' '.join(f'(= {at(x,j)} {at(y,j)})' for j in range(5) if (x^y)>>j&1)+')')
    start=[decl('s'+str(j)) for j in range(5)]
    cur=start.copy()
    for t,ch in enumerate(w):
        i=ord(ch)-65
        v=decl('v'+str(t))
        for x in range(32):
            if x>>i&1:continue
            add('(or '+' '.join(neg(cur[j]) if x>>j&1 else cur[j] for j in range(5) if i!=j)+f' (= {v} {at(x,i)}))')
        cur[i]=v
    add('(or '+' '.join(cur)+')')
    lines+=['(check-sat)']
    params=start+[at(x,j) for x in range(32) for j in range(5) if not x>>j&1]
    return '\n'.join(lines),'(get-value ('+' '.join(params)+'))'
def test(w):
    z=C.CDLL(C.util.find_library("z3") or "libz3.so.4")
    def fn(name,types,ret):
        f=getattr(z,"Z3_"+name);f.argtypes=types;f.restype=ret;return f
    V=C.c_void_p;S=C.c_char_p
    cfg=fn("mk_config",[],V)()
    c=fn("mk_context",[V],V)(cfg)
    fn("del_config",[V],None)(cfg)
    q=fn('eval_smtlib2_string',[V,S],S)
    a,b=smt(w);res=q(c,a.encode()).decode().strip()
    if res=='sat':
        d={k:int(v=='true') for k,v in re.findall(r'\((\w+)\s+(true|false)\)',q(c,b.encode()).decode())}
        g=[sum(d['g%d_%d'%(x&~(1<<i),i)]<<i for i in range(5)) for x in range(32)]
        s=sum(d['s%d'%i]<<i for i in range(5));x=s
        for ch in w:x^=(x^g[x])&(1<<(ord(ch)-65))
        assert x and not g[0] and all((x^y)&~(g[x]^g[y]) for x in range(32) for y in range(x))
        res=','.join([w,'sat',str(s),str(x),' '.join(map(str,g))])
    else:res=w+','+res
    fn("del_context",[V],None)(c)
    return res
if __name__=="__main__":
    for w in sys.argv[1:]:print(test(w),flush=True)

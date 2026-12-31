from followup import *
def build():
    out=[]
    for f,i,s,b in samples(16,6):
        w=world(f,s)
        traces=[]
        for kind,n in [('target_now',6),('target_fixed',6),('target_event',2),('cycle_event',2)]:
            log=replay(w,kind,b,224,n)
            traces.append([[a,y,z,S.bit_count(),k,int(not S&1)] for a,y,z,S,k in log])
        out.append([f,w[1],w[2],w[3],w[4],traces])
    text=Path('template.txt').read_text()
    Path('Genesis-4-Lab.html').write_text(text.replace('DATA_MARKER',json.dumps(out,separators=(',',':'))))
if __name__=='__main__':build()

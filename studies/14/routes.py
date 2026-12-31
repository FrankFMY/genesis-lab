from basics import *
from matched import event,position
import tempfile,subprocess,os
def main():
    z=load('timer');r,s=z['r'],z['s']
    # A fifth trace is absent from both routes. The others evolve as in an idle block.
    for h in product(I,repeat=4):
        action=run(h+(0,),pulse(4,2,10),r,s)
        assert action[:4]==h and action[4]!=0
    with tempfile.TemporaryDirectory()as d:
        path=d+'/routes'
        subprocess.run([os.environ.get('CXX','g++'),'-O3','-std=c++17','routes.cpp','-o',path],check=True)
        subprocess.run([path,signature(r),signature(s)],check=True)
    a=read('routes')
    print({k:sum(int(r[k])for r in a)for k in list(a[0])[2:]})
if __name__=='__main__':main()

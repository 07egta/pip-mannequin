import sys; sys.path.insert(0,'/home/claude/cad-9f56/gen6')
import json
from drill import *
import phys
from multiprocessing import Pool
def f(a):
    so,kn,an,hp=a; phys.SOLE=so; import drill; drill.SOLE=so
    s={'knee':-kn,'ankle':-an,'hip':-hp}
    n=sum(stand(T=1.6,seed=i+1,noise=1.,slop=s) for i in range(14))
    def mx(v):
        r=0
        for g in(2,3,4,5):
            if stand(T=1.6,push=(0,v*g,.5),slop=s): r=g
            else: break
        return r
    return a,n,mx(1),mx(-1)
if __name__=='__main__':
    L=[(so,3.65,an,hp) for so in(2.5,3.5,4.5) for an in(2.4,3.4) for hp in(15.5,17.8,20)]+[(3.5,2.5,3.4,17.8),(3.5,5,3.4,17.8)]
    with Pool(8) as p:
        for r in p.imap(f,L): print('sole %.1f knee %.1f ankle %.1f hip %.1f'%r[0],'random',r[1],'/14 push back/fwd',r[2],r[3],flush=True)

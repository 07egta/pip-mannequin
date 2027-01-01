from drill import *
from multiprocessing import Pool
def f(a):
    kn,an,hp=a; s={'knee':-kn,'ankle':-an,'hip':-hp}
    n=sum(stand(T=1.6,seed=i+1,noise=1.,slop=s) for i in range(24))
    sl=[max([0]+[x for x in(2,3,4,5,6) if all(stand(T=1.6,slope=y,dslope=ds,slop=s) for y in (2,3,4,5,6) if y<=x)]) for ds in(90,-90)]
    return a,n,sl
if __name__=='__main__':
    L=[(kn,an,hp) for kn in(4.2,5.5,6.5) for an in(2.7,3.7) for hp in(14.5,16.3,18)]
    with Pool(2) as p:
        for r in p.imap(f,L): print('knee %.1f ankle %.1f hip %.1f'%r[0],'random',r[1],'/24 slope back/front',r[2],flush=True)

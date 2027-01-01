import sys
from drill import *
from multiprocessing import Pool
def f(a):
    k,an,h=a; s=dict(knee=k,ankle=an,hip=h)
    ok=sum(stand(T=2.5,seed=i+1,noise=1.,slop=s) for i in range(24)); r=settle_(s); return a,ok,r
def settle_(s):
    from stance import settle; r=settle(s)[0]; return {k:round(float(r[k]),1) for k in('heel','toe','ankle','knee','hip')}
if __name__=='__main__':
    L=[(k,a,h) for k in(-2,-3,-4) for a in(-2.7,-4,-5) for h in(-11,-14,-17)]
    with Pool() as p:
        for r in sorted(p.map(f,L),key=lambda r:-r[1]): print(*r)

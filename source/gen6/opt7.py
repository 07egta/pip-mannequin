import sys
from opt6 import *
import phys
def g(a):
    k,an,h,so=a; phys.SOLE=so; import drill; drill.SOLE=so
    s=dict(knee=k,ankle=an,hip=h); ok=sum(stand(T=2.5,seed=i+1,noise=1.2,slop=s) for i in range(24)); from stance import settle; r=settle(s,sole=so)[0]
    return a,ok,{k_:round(float(r[k_]),1) for k_ in('heel','toe','ankle','knee','hip')},r['lean']
if __name__=='__main__':
    print(STOPS); L=[(STOPS['knee'],STOPS['ankle'],h,so) for h in(-15,-17,-19) for so in(1,2,3)]
    with Pool() as p:
        for r in sorted(p.map(g,L),key=lambda r:-r[1]): print(*r)

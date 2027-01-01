from stance import *
import itertools
def worst(hip,sole,kn,an,tol=1.0,waists=None):
    m={}
    for dw in (STOPS['waist'],STOPS['waist_back']):
        for dh,dk,da,ds in itertools.product((-tol,tol),(-tol,tol),(-tol,tol),(0,)):
            r=settle({'hip':-hip+dh,'knee':-kn+dk,'ankle':-an+da,'waist':dw+ds},sole)[0]
            for k in('heel','toe','ankle','knee','hip'): m[k]=min(m.get(k,99),r[k])
    return m
for kn in (4.2,5.2):
  for sole in (1.5,2,2.5):
    for hip in (13,14.5,16):
        w=worst(hip,sole,kn,2.7); r=settle({'hip':-hip,'knee':-kn},sole)[0]
        print('knee',kn,'sole',sole,'hip',hip,{k:round(float(v),1) for k,v in w.items()},r['lean'])

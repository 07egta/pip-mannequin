from stance import *
import itertools
def worst(hip,sole,kn=4.2,an=2.7,wd=3.5,tol=1.0):
    m={}
    for dw in (STOPS['waist'],wd):
        for dh,dk,da in itertools.product((-tol,tol),repeat=3):
            r=settle({'hip':-hip+dh,'knee':-kn+dk,'ankle':-an+da,'waist':dw},sole)[0]
            for k in('heel','toe','ankle','knee','hip'): m[k]=min(m.get(k,99),r[k])
    return m
if __name__=='__main__':
  for sole in (1,1.5,2,2.5):
    for hip in (13,15,17):
        w=worst(hip,sole); r=settle({'hip':-hip},sole)[0]
        print(sole,hip,{k:round(float(v),1) for k,v in w.items()},'nom heel %.1f h %.0f'%(r['heel'],r['com_h']),r['lean'])

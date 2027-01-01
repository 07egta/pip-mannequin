"""how hard the elbow and knee catch at each angle: overlap of ridge and cheek in mm3, degree by degree. Lows are the clicks. python3 click.py FIG"""
import sys; A=sys.argv[1:]; sys.argv=['x']
import numpy as np,common; from see import load; from mk import *
def man(t): return M(m3.Mesh(np.asarray(t.vertices,np.float32),np.asarray(t.faces,np.uint32)))
P=load(common.W+(A[0] if A else 'fig')+'.pkl'); F=np.diag([1,-1,1.]); car=lambda B:np.c_[F@B[:,:3]@F,F@B[:,3]]
for nm,up,lo,j in(('elbow','humerus_r','forearm_r',J['elbow']),('knee','femur_r','shin_r',J['knee'])):
    a,b=man(P[up]),man(P[lo]); pl=np.c_[np.eye(3),np.zeros(3)]
    if nm=='elbow': pl=car(R3(Rh(AO),J['shoulder']['c'])); iv=np.c_[pl[:,:3].T,-pl[:,:3].T@pl[:,3]]; a,b=a.transform(iv),b.transform(iv)
    v=[(a^b.transform(car(R3(Fx(-j['side']*t),j['c'])))).volume() for t in range(0,j['bend']+1)]; print(nm,'0-30 by 1 deg',[round(x,3) for x in v[:31]])
    k=j['click']; on=np.array([v[t] for t in range(k,j['bend']-4,k)]); off=np.array([v[t+k//2] for t in range(k,j['bend']-4,k) if t+k//2<=j['bend']]); print(nm,'at the clicks',on.round(3),'between',off.round(3),'mean ratio',round(float(on.mean()/off.mean()),2))

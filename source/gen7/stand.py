"""standing: centre of mass, support polygon, tip angles; and the worst case of completely loose joints, each resting on its own stop"""
import sys,numpy as np,math
from see import *; from spec import *; from scipy.spatial import ConvexHull
import itertools
def mass(P): return {k:(t.volume,t.center_mass) for k,t in P.items()}
N0=np.array([0,math.sin(math.radians(SOLE)),math.cos(math.radians(SOLE))])
from see import TOEI
N0F={'foot_r':TOEI[:3,:3].T@N0,'foot_l':(MIR@TOEI@MIR)[:3,:3].T@N0}      # sole normal of each foot as printed
def sole(t):
    v=t.vertices; n=N0F['foot_r' if v[:,0].mean()>0 else 'foot_l']; d=v@n; return v[d<d.min()+.06]
def state(P,MA,p,loose=True):
    """put the soles on the ground, return centre of mass and the margin to every edge of the support"""
    T=pose(p); g=T['foot_r']; n=g[:3,:3]@N0F['foot_r']; ax=np.cross(n,[0,0,1]); s=np.linalg.norm(ax); R=np.eye(3)
    if s>1e-9: ax/=s; K=np.array([[0,-ax[2],ax[1]],[ax[2],0,-ax[0]],[-ax[1],ax[0],0]]); R=np.eye(3)+s*K+(1-n[2])*K@K
    f=[]; 
    for k in('foot_r','foot_l'): v=sole(P[k]); f.append((v@T[k][:3,:3].T+T[k][:3,3])@R.T)
    z=min(a[:,2].min() for a in f); M=sum(m for m,_ in MA.values()); C=sum(m*(R@(T[k][:3,:3]@c+T[k][:3,3])) for k,(m,c) in MA.items())/M; C[2]-=z
    F=np.concatenate(f)[:,:2]; h=ConvexHull(F); d=-(h.equations[:,:2]@C[:2]+h.equations[:,2]); H=F[h.vertices]
    fwd=C[1]-F[:,1].min(); back=F[:,1].max()-C[1]; return dict(com=C.round(2),h=C[2],front=fwd,back=back,side=d.min() if 0 else min(abs(F[:,0]).max()-abs(C[0]),9e9),tip=[round(math.degrees(math.atan2(a,C[2])),1) for a in(fwd,back,abs(F[:,0]).max()-abs(C[0]))],margin=d.min(),R=R,T=T)
def above(P,MA,st,j):   # weight above a joint: how far ahead of its axis (mm, + = in front)
    up={'ankle':('shin','femur','thigh','pelvis','torso','head','upper','hume','fore','hand'),'knee':('femur','thigh','pelvis','torso','head','upper','hume','fore','hand'),'hip':('pelvis','torso','head','upper','hume','fore','hand'),'waist':('torso','head','upper','hume','fore','hand')}[j]; own={'ankle':'shin_r','knee':'thigh_r','hip':'pelvis','waist':'pelvis'}[j]
    R,T=st['R'],st['T']; m=sum(v[0] for k,v in MA.items() if k.startswith(up)); c=sum(v[0]*(R@(T[k][:3,:3]@v[1]+T[k][:3,3])) for k,v in MA.items() if k.startswith(up))/m; q=np.array(J[j]['c'])*[1,-1,1]; q=R@(T[own][:3,:3]@q+T[own][:3,3]); return q[1]-c[1]
if __name__=='__main__':
    P=load(sys.argv[1] if len(sys.argv)>1 else FIG); MA=mass(P); arms={'sh_r':(0,8),'sh_l':(0,8)}
    s=state(P,MA,arms); print('as printed, arms down: com',s['com'],'mm ahead of heel %.1f of %.1f (%.0f%%)'%(s['back'],s['back']+s['front'],100*s['back']/(s['back']+s['front'])),'tips at front/back/side',s['tip'],'| weight ahead of ankle %.1f knee %.1f hip %.1f waist %.1f'%tuple(above(P,MA,s,j) for j in('ankle','knee','hip','waist')))
    print('completely loose: each joint resting on its own stop (ankle forward, knee straight, hip and waist back)')
    for ex in(0,2):      # ex: a little more travel than designed, from the clearance
        an,kn,hp,wa=-J['ankle'].get('stop',J['ankle']['back'])-ex,-J['knee']['back'],J['hip']['flex'][0]-ex,J['waist']['nod'][0]-ex; p=dict(arms,an_r=an,an_l=an,hip_r=(hp,0),hip_l=(hp,0),kn_r=kn,kn_l=kn,waist=(wa,0,0)); s=state(P,MA,p); a={j:round(float(above(P,MA,s,j)),1) for j in('ankle','knee','hip','waist')}
        ok=a['ankle']>0 and a['knee']>0 and a['hip']<0 and a['waist']<0 and s['margin']>0; print(' stops +%d deg: stands %s, %.1f mm to the toe edge, %.1f to the heel, weight ahead of'%(ex,ok,s['front'],s['back']),a)

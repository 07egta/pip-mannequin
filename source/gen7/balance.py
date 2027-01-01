"""balance of posed figures on one or both feet (joints assumed to hold): lowest tip angle to any edge of the support"""
import sys,math,numpy as np; from stand import *; from scipy.optimize import brentq
P=load(); MA=mass(P); rel=lambda T,k:T[k]
def solve(p,feet=('foot_r',),main='foot_r'):
    T=pose(p); n=T[main][:3,:3]@N0F[main]; n/=np.linalg.norm(n); ax=np.cross(n,[0,0,1]); s=np.linalg.norm(ax); R=np.eye(3)
    if s>1e-9: ax/=s; K=np.array([[0,-ax[2],ax[1]],[ax[2],0,-ax[0]],[-ax[1],ax[0],0]]); R=np.eye(3)+s*K+(1-n[2])*K@K
    S=[(sole(P[k])@T[k][:3,:3].T+T[k][:3,3])@R.T for k in feet]; z=S[0][:,2].mean(); gap=max(abs(f[:,2]-z).max() for f in S); M=sum(m for m,_ in MA.values()); C=sum(m*(R@(T[k][:3,:3]@c+T[k][:3,3])) for k,(m,c) in MA.items())/M
    h=ConvexHull(np.concatenate(S)[:,:2]); d=-(h.equations[:,:2]@C[:2]+h.equations[:,2]); low=min(((t.vertices@T[k][:3,:3].T+T[k][:3,3])@R.T)[:,2].min() for k,t in P.items() if k not in feet)-z
    return dict(margin=round(float(d.min()),1),tip=round(math.degrees(math.atan2(d.min(),C[2]-z)),1),soles_off=round(float(gap),2),rest_above=round(float(low),1))
arms={'sh_r':(0,10),'sh_l':(0,10)}
POS={}
for o in(10,20): POS[f'legs apart {o}/{o}']=(dict(arms,hip_r=(0,o),hip_l=(0,o),an_r=(0,o),an_l=(0,o)),('foot_r','foot_l'))
def stride(f):
    def h(k): p=dict(arms,hip_r=(f,0),kn_r=k,an_r=f-k,hip_l=(-8,0),kn_l=0,an_l=-8); T=pose(p); q=[((sole(P[k])@T[k][:3,:3].T+T[k][:3,3])@N0).mean() for k in('foot_r','foot_l')]; return q[0]-q[1],p
    ks=np.linspace(0,60,121); i=min(ks,key=lambda k:abs(h(k)[0])); return h(i)[1]
for f in(15,): p=stride(f); POS[f'step, front hip {f} (knee {p["kn_r"]:.0f}, ankle {p["an_r"]:.0f})']=(p,('foot_r','foot_l'))
best=None
for s in np.arange(0,10.1,1):
    for a in np.arange(-8,9,2):
        for w in(0,-10,10):
            p=dict(arms,an_r=(a,-s),hip_l=(45,0),kn_l=70,waist=(0,w,0)); r=solve(p)
            if best is None or r['tip']>best[0]: best=(r['tip'],p,s,a,w)
POS[f'one leg (ankle side {best[2]:.0f}, toes {best[3]}, waist side {best[4]})']=(best[1],('foot_r',))
p=dict(arms,hip_l=(45,0),kn_l=70); POS['one leg, ankle not tilted']=(p,('foot_r',))
if __name__=='__main__':
    for n,(p,f) in POS.items(): print(f'{n:52s}',solve(p,f))

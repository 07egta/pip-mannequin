"""Measures the NURBS skins against class-A limits and writes them as STEP.  python3 nurbs_check.py FIG
1 inside each surface: smallest continuity by its knots, and the real jump of normal, curvature and curvature change across every knot line (one-sided values)
2 closing line: the same, between the start and the end of the surface
3 printed mesh against the NURBS, where nothing else was added or cut  4 NURBS against the sculpted form it was fitted to"""
import sys; A=sys.argv[1:]; sys.argv=['x']
import numpy as np,common,trimesh,parts as P; from nurbs import *; from see import load
from OCP.gp import gp_Pnt,gp_Vec
def frame(S,u,v,lu,lv):      # position, unit normal and the principal curvatures from one chosen side
    p=gp_Pnt(); V=[gp_Vec() for _ in range(9)]; S.LocalD3(u,v,*lu,*lv,p,*V); g=lambda w:np.array([w.X(),w.Y(),w.Z()]); a,b,aa,bb,ab=[g(w) for w in V[:5]]; n=np.cross(a,b); n/=np.linalg.norm(n); I=np.array([[a@a,a@b],[a@b,b@b]]); J=np.array([[aa@n,ab@n],[ab@n,bb@n]]); W=np.linalg.solve(I,J); return np.array([p.X(),p.Y(),p.Z()]),n,np.sort(np.linalg.eigvals(W).real),np.concatenate([g(w) for w in V[5:]])
def jumps(S,z0,z1):
    o=[]; nu=S.NbUKnots(); nv=S.NbVKnots(); e=lambda a,b:(np.linalg.norm(a[0]-b[0]),np.degrees(2*np.arcsin(min(1,np.linalg.norm(a[1]-b[1])/2))),np.abs(a[2]-b[2]).max(),np.linalg.norm(a[3]-b[3])/max(np.linalg.norm(a[3]),1e-9))
    for v in np.linspace(z0+.3,z1-.3,25):
        j=S.LocateV if 0 else None; kv=next(i for i in range(1,nv) if S.VKnot(i)<=v<=S.VKnot(i+1)); lv=(kv,kv+1)
        for i in range(2,nu): u=S.UKnot(i); o.append(e(frame(S,u,v,(i-1,i),lv),frame(S,u,v,(i,i+1),lv)))
        o.append(e(frame(S,S.UKnot(1),v,(1,2),lv),frame(S,S.UKnot(nu),v,(nu-1,nu),lv)))
    for u in np.linspace(.05,6.2,40):
        ku_=next(i for i in range(1,nu) if S.UKnot(i)<=u<=S.UKnot(i+1)); lu=(ku_,ku_+1)
        for i in range(2,nv): v=S.VKnot(i); o.append(e(frame(S,u,v,lu,(i-1,i)),frame(S,u,v,lu,(i,i+1))))
    return np.max(o,0)
def main(fig):
    from OCP.STEPControl import STEPControl_Writer,STEPControl_AsIs; from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeFace; from OCP.Interface import Interface_Static
    Q=load(common.W+fig+'.pkl'); W=STEPControl_Writer(); N={'leg':('shin_r','femur_r','thigh_r'),'arm':('forearm_r','humerus_r','upper_arm_r'),'trunk':('pelvis','torso')}; rows=[]
    for nm,parts_ in N.items():
        t=P.tube(nm); pl=P.ARMP if nm=='arm' else np.c_[np.eye(3),np.zeros(3)]; S=t.occ(M=pl); deg=(S.UDegree(),S.VDegree()); cont=min(deg[0]-max(S.UMultiplicity(i) for i in range(2,S.NbUKnots())),deg[1]-max(S.VMultiplicity(i) for i in range(2,S.NbVKnots())))
        g0,g1,g2,g3=jumps(S,t.z0,t.z1)
        # exact spline r=R(u,z) against the STEP surface and against the mesh
        g=lambda p:(lambda q:np.hypot(q[:,0]-t.c[0],q[:,1]-t.c[1])-t.R(np.arctan2(q[:,1]-t.c[1],q[:,0]-t.c[0]),q[:,2]))(((p*[1,-1,1])-pl[:,3])@pl[:,:3])
        pts=[]; [pts.append((lambda q:(q.X(),q.Y(),q.Z()))(S.Value(float(u),float(v)))) for u in np.linspace(0,TAU,97) for v in np.linspace(t.z0,t.z1,60)]; occ=np.abs(g(np.array(pts))).max()
        d=[]; area=0
        for k in parts_:
            m=Q[k]; v,f=trimesh.sample.sample_surface(m,40000,seed=1); q=((v*[1,-1,1])-pl[:,3])@pl[:,:3]; ok=(q[:,2]>t.z0+t.fades[0])&(q[:,2]<t.z1-t.fades[1])&(v[:,1]<-.05); e=g(v[ok]); d.append(e)
        d=np.abs(np.concatenate(d)); d=d[d<.3]; U,Z,e=t.err; i=(Z>t.z0+t.fades[0])&(Z<t.z1-t.fades[1]); e=np.abs(e[:,i]); rows.append((nm,f'degree {deg[0]}x{deg[1]}',f'poles {S.NbUPoles()}x{S.NbVPoles()}',f'C{cont} inside',f'largest jump: position {g0:.1e} mm, normal {g1:.1e} deg, curvature {g2:.1e} 1/mm, 3rd derivative {g3:.1e}',f'STEP-spline {occ:.4f} mm',f'mesh skin: median {np.median(d):.4f} mm off, {100*np.mean(d<.01):.0f}% within 0.01 (edges of seams are rounded on purpose)',f'from the sculpted form where the NURBS rules alone: max {e.max():.3f} rms {np.sqrt((e**2).mean()):.3f} mm, {100*np.mean(e<.2):.1f}% within 0.2'))
        for s in((1,-1) if nm!='trunk' else(1,)):
            T=S
            if s<0:
                from OCP.gp import gp_Ax2,gp_Dir; T=S.Mirrored(gp_Ax2(gp_Pnt(0,0,0),gp_Dir(1,0,0)))
            W.Transfer(BRepBuilderAPI_MakeFace(T,1e-4).Face(),STEPControl_AsIs)
    for r in rows: print(' | '.join(r))
    import contextlib; W.Write('../../variants/skin_nurbs.step')
if __name__=='__main__': main(A[0] if A else 'fig')

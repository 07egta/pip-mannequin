"""The outer skin of each limb and of the trunk as ONE B-spline surface of degree 5 with single knots: no patch edges, and continuous up to the 4th derivative (so better than G3) everywhere.
Fitted to the shape made in parts.py by least squares with a penalty on the change of curvature (3rd derivative), the usual class-A fairness measure.
step(): the same surfaces as real NURBS (rational weights all 1) for CAD, written with OpenCASCADE. Measured in nurbs_check.py."""
import numpy as np
from scipy.interpolate import BSpline
from scipy.ndimage import map_coordinates,gaussian_filter1d
D=5; TAU=2*np.pi
def s3(t): t=np.clip(t,0,1); return t**4*(35-84*t+70*t*t-20*t**3)      # 0 to 1, flat up to the 3rd derivative at both ends
def kz(a,b,n): return np.r_[[a]*D,np.linspace(a,b,n-D+1),[b]*D]
def ku(n): return TAU/n*np.arange(-D,n+D+1)      # periodic
def bu(u,n,d=0):
    u=np.mod(u,TAU); t=ku(n); m=len(t)-D-1; A=np.stack([BSpline(t,np.eye(m)[i],D)(u,nu=d) for i in range(m)],1); B=A[:,:n].copy(); B[:,:m-n]+=A[:,n:]; return B
def bz(z,a,b,n,d=0): t=kz(a,b,n); return BSpline(t,np.eye(n),D)(np.clip(z,a,b),nu=d)
class Tube:
    """r = R(angle, z) about a straight centre line; R is the spline"""
    def __init__(s,f,g,z0,z1,cx,ch,nu=22,pitch=4.5,lam=2e-3,rmax=17.):
        s.z0,s.z1,s.c=z0,z1,(cx,ch); s.nu=nu; s.nz=max(int((z1-z0)/pitch)+D,D+3); U=np.arange(240)*TAU/240; Z=np.arange(z0,z1+.01,.4); r=np.arange(.5,rmax,.05)
        x=cx+np.cos(U)[:,None]*r; h=ch+np.sin(U)[:,None]*r; R=np.empty((len(U),len(Z)))
        for j,z in enumerate(Z):
            k=(z-g.o[2])/g.S; i=int(min(k,g.n[2]-2)); q=f[:,:,i]*(1-k+i)+f[:,:,i+1]*(k-i); v=map_coordinates(q,[(x-g.o[0])/g.S,(h-g.o[1])/g.S],order=1,mode='nearest')
            p=np.argmax(v>0,1); assert (v[:,0]<0).all() and (p>0).all(),('centre line leaves the limb',z); a=np.arange(len(U)); R[:,j]=r[p-1]+.05*v[a,p-1]/(v[a,p-1]-v[a,p])
        A=bu(U,s.nu); B=bz(Z,z0,z1,s.nz); m=lam; Au=bu(U,s.nu,3)/9.**3*len(U)**0; Bz=bz(Z,z0,z1,s.nz,3)
        # minimise |A C B' - R|^2 + m (|A3 C B'|^2 + |A C B3'|^2), lengths in mm
        L=5.**3*m**.5; n=s.nu*s.nz; AA,BB=A.T@A,B.T@B; M=np.kron(AA+(L*Au).T@(L*Au),BB)+np.kron(AA,(L*Bz).T@(L*Bz)); s.C=np.linalg.solve(M+1e-9*np.eye(n),(A.T@R@B).ravel()).reshape(s.nu,s.nz); e=A@s.C@B.T-R; s.err=(U,Z,e); s.fit=(float(np.abs(e).max()),float(np.sqrt((e**2).mean())))
        # tables for fast, exact evaluation on a grid
    def R(s,u,z,du=0,dz=0): return np.einsum('ij,jk,ik->i',bu(u,s.nu,du),s.C,bz(z,s.z0,s.z1,s.nz,dz))
    def field(s,g):
        from scipy.ndimage import spline_filter1d
        X,Y=g.x[:,:,0]-s.c[0],g.h[:,:,0]-s.c[1]; r=np.hypot(X,Y); u=np.arctan2(Y,X).ravel(); z=g.z.ravel(); A=bu(u,s.nu)@s.C; Au=bu(u,s.nu,1)@s.C; B=bz(z,s.z0,s.z1,s.nz); Bz=bz(z,s.z0,s.z1,s.nz,1)
        R=(A@B.T).reshape(g.n); Ru=(Au@B.T).reshape(g.n); Rz=(A@Bz.T).reshape(g.n); return ((r[:,:,None]-R)/np.sqrt(1+(Ru/R)**2+Rz**2)).astype(np.float32)
    def put(s,f,g,a,b):      # the spline replaces the form between the two heights; a,b: how long it takes at the lower and the upper end
        w=s3((g.z-s.z0)/a)*s3((s.z1-g.z)/b); k=np.flatnonzero(w.ravel()>0)
        if not len(k): return f
        i,j=k[0],k[-1]+1; import copy; q=copy.copy(g); q.z=g.z[:,:,i:j]; q.n=[g.n[0],g.n[1],j-i]; o=np.array(np.broadcast_to(f,g.n),np.float32); o[:,:,i:j]+=w[:,:,i:j]*(np.clip(s.field(q),-9,9)-np.clip(o[:,:,i:j],-9,9)); return o
    def occ(s,nu=44,M=None):      # the same surface as a NURBS surface x,y,z(u,v); M: 3x4 placement in (x,h,z)
        from OCP.Geom import Geom_BSplineSurface; from OCP.collections import Array2_gp_Pnt as TColgp_Array2OfPnt,Array1_double as TColStd_Array1OfReal,Array1_int as TColStd_Array1OfInteger; from OCP.gp import gp_Pnt
        U=np.arange(360)*TAU/360; Zg=BSpline(kz(s.z0,s.z1,s.nz),np.eye(s.nz),D); grev=np.array([kz(s.z0,s.z1,s.nz)[i+1:i+D+1].mean() for i in range(s.nz)])
        Rc=bu(U,s.nu)@s.C; A=bu(U,nu); P=[np.linalg.lstsq(A,Rc*np.cos(U)[:,None],rcond=None)[0]+s.c[0],np.linalg.lstsq(A,Rc*np.sin(U)[:,None],rcond=None)[0]+s.c[1],np.tile(grev,(nu,1))]; P=np.stack(P,2)
        if M is not None: P=P@M[:,:3].T+M[:,3]
        P=np.stack([P[...,0],-P[...,1],P[...,2]],2); P=np.concatenate([P,P[:D]],0); t=ku(nu); T=TColgp_Array2OfPnt(1,len(P),1,s.nz)      # first and last D poles coincide: closed, with the same continuity at the closing line
        for i in range(len(P)):
            for j in range(s.nz): T.SetValue(i+1,j+1,gp_Pnt(*map(float,P[i,j])))
        def kn(v,mm):
            a=TColStd_Array1OfReal(1,len(v)); b=TColStd_Array1OfInteger(1,len(v)); [(a.SetValue(i+1,float(x)),b.SetValue(i+1,int(y))) for i,(x,y) in enumerate(zip(v,mm))]; return a,b
        zk=np.linspace(s.z0,s.z1,s.nz-D+1); uk,um=kn(t,[1]*len(t)); vk,vm=kn(zk,[D+1]+[1]*(len(zk)-2)+[D+1]); S=Geom_BSplineSurface(T,uk,vk,um,vm,D,D,False,False); S.Segment(0.,TAU,s.z0,s.z1); return S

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
class Blob:
    """A rounded end (head, shoulder, hand, foot) as ONE spline too: r = R(u,v) along rays from a centre, in a space stretched by sc so that long shapes look round.
    Such a surface has two poles where all its lines meet. A Moebius map moves them to the directions A and B, and both are laid where nothing is seen: inside a joint and under the bed side."""
    def __init__(s,f,g,c,sc,A,B,nu=40,nv=26,lam=1e-4,ok=None,m0=.3,m1=.3,rmax=3.,n=(300,200),step=.01):
        from scipy.ndimage import spline_filter; from scipy import sparse as sp
        s.c,s.sc=np.array(c,float),np.array(sc,float); un=lambda v:np.array(v,float)/np.linalg.norm(v); s.B=b=un(B); A=un(A); e=A-b*(A@b); e=e if np.linalg.norm(e)>1e-6 else np.cross(b,[1.,0,0]); s.e1=un(e); s.e2=np.cross(b,s.e1); s.wA=(A@s.e1)/(1-A@b); s.k=(2/(1-A@b))**.5
        s.nu,s.nv,s.v0,s.v1=nu,nv,m0,np.pi-m1; U=np.arange(n[0])*TAU/n[0]; V=np.linspace(s.v0,s.v1,n[1]); d=s.dir(U[:,None],V[None,:]).reshape(-1,3)
        F=spline_filter(np.clip(np.broadcast_to(f,g.n),-4,4).astype(float),order=3); r=np.arange(.05,rmax,step); v=np.full((len(d),len(r)),9.,np.float32)
        for k,t in enumerate(r):
            q=(s.c+d*t*s.sc-g.o)/g.S; i=((q>=0)&(q<=np.array(g.n)-1)).all(1)
            if i.any(): v[i,k]=map_coordinates(F,q[i].T,order=3,prefilter=False,mode='nearest')
        i0=(v[:,:8].min(1)<0); p=np.argmax((v[:,1:]>=0)&(v[:,:-1]<0),1); a=np.arange(len(d)); ok_=i0&(v[a,p]<0)&(v[a,p+1]>=0)&(v[a,p+1]<2); w0,w1=v[a,p],np.maximum(v[a,p+1],1e-9); R=r[p]+step*w0/(w0-w1); R[~ok_]=np.median(R[ok_]); P=s.c+d*R[:,None]*s.sc
        if ok is not None: ok_&=ok(P[:,0],P[:,1],P[:,2])
        Bu,Bv=sp.csr_matrix(bu(U,nu)),sp.csr_matrix(bz(V,s.v0,s.v1,nv)); M=sp.kron(Bu,Bv,'csr'); W=sp.diags(ok_*1.); hu,hv=TAU/nu,(s.v1-s.v0)/(nv-D); N=(M.T@W@M)
        for k,l in((3,lam),(2,1e-7)): a_=sp.csr_matrix(bu(U,nu,k))*hu**k; b_=sp.csr_matrix(bz(V,s.v0,s.v1,nv,k))*hv**k; N=N+l*(sp.kron(a_.T@a_,Bv.T@Bv)+sp.kron(Bu.T@Bu,b_.T@b_))
        from scipy.linalg import cho_solve,cho_factor; N=N.toarray(); N[np.diag_indices(len(N))]+=1e-9; s.C=cho_solve(cho_factor(N,overwrite_a=True),M.T@(ok_*R)).reshape(nu,nv)
        # how far the spline lies from the form, along the normal
        E=(M@s.C.ravel()); Q=s.c+d*E[:,None]*s.sc; q=(Q-g.o)/g.S; e=map_coordinates(F,q.T,order=3,prefilter=False,mode='nearest'); s.err=(Q,np.where(ok_,e,0),ok_); s.fit=(float(np.abs(e[ok_]).max()),float((e[ok_]**2).mean()**.5)); s.tab()
    def tab(s,a=1440,b=900): U=np.arange(-3,a+4)*TAU/a; V=np.linspace(s.v0,s.v1,b); s.T=(bu(U,s.nu)@s.C@bz(V,s.v0,s.v1,s.nv).T,a,b)
    def dir(s,u,v): w=np.tan(v/2)*np.exp(1j*u)*s.k+s.wA; q=np.abs(w)**2; i=1/(1+q); return (2*w.real*i)[...,None]*s.e1+(2*w.imag*i)[...,None]*s.e2+((q-1)*i)[...,None]*s.B
    def uv(s,X):      # points in the stretched space -> radius, u, v
        r=np.sqrt((X**2).sum(-1))+1e-9; d=X/r[...,None]; w=((d@s.e1+1j*(d@s.e2))/np.maximum(1-d@s.B,1e-9)-s.wA)/s.k; return r,np.mod(np.angle(w),TAU),2*np.arctan(np.abs(w))
    def R(s,u,v,du=0,dv=0): return np.einsum('ij,jk,ik->i',bu(u,s.nu,du),s.C,bz(v,s.v0,s.v1,s.nv,dv))
    def dist(s,P):      # signed distance (first order) of points (x,h,z)
        def F(P): r,u,v=s.uv((P-s.c)/s.sc); T,a,b=s.T; return r-map_coordinates(T,[u/TAU*a+3,(np.clip(v,s.v0,s.v1)-s.v0)/(s.v1-s.v0)*(b-1)],order=3,mode='nearest')
        e=.02; G=[(F(P+e*n)-F(P-e*n))/(2*e) for n in np.eye(3)]; return F(P)/np.sqrt(sum(q*q for q in G))
    def put(s,f,g,w):      # w: weight field, 1 where the spline alone is the shape
        f=np.array(np.broadcast_to(f,g.n),np.float32); w=np.broadcast_to(w,g.n); k=(w>0)&(np.abs(f)<1.6); f[k]+=(w[k]*(np.clip(s.dist(g.pts(k).astype(float)),-3,3)-f[k])).astype(np.float32); return f
    def occ(s,nu=None,nv=None,M=None):
        nu,nv=nu or int(1.3*s.nu),nv or int(1.3*s.nv); U=np.arange(4*nu)*TAU/(4*nu); V=np.linspace(s.v0,s.v1,4*nv); P=s.c+s.dir(U[:,None],V[None,:])*(bu(U,s.nu)@s.C@bz(V,s.v0,s.v1,s.nv).T)[...,None]*s.sc
        iu,iv=np.linalg.pinv(bu(U,nu)),np.linalg.pinv(bz(V,s.v0,s.v1,nv)); return geom(np.stack([iu@P[...,i]@iv.T for i in range(3)],2),s.v0,s.v1,M)
def geom(P,a,b,M=None):      # poles (periodic in the first direction, x,h,z) -> OpenCASCADE surface
    from OCP.Geom import Geom_BSplineSurface; from OCP.collections import Array2_gp_Pnt as A2,Array1_double as AD,Array1_int as AI; from OCP.gp import gp_Pnt
    nu,nz=P.shape[:2]; P=P if M is None else P@M[:,:3].T+M[:,3]; P=np.stack([P[...,0],-P[...,1],P[...,2]],2); P=np.concatenate([P,P[:D]],0); t=ku(nu); T=A2(1,len(P),1,nz)
    for i in range(len(P)):
        for j in range(nz): T.SetValue(i+1,j+1,gp_Pnt(*map(float,P[i,j])))
    def kn(v,mm):
        x=AD(1,len(v)); y=AI(1,len(v)); [(x.SetValue(i+1,float(p)),y.SetValue(i+1,int(q))) for i,(p,q) in enumerate(zip(v,mm))]; return x,y
    zk=np.linspace(a,b,nz-D+1); uk,um=kn(t,[1]*len(t)); vk,vm=kn(zk,[D+1]+[1]*(len(zk)-2)+[D+1]); S=Geom_BSplineSurface(T,uk,vk,um,vm,D,D,False,False); S.Segment(0.,TAU,a,b); return S

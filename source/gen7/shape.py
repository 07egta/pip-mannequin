"""The outer form as NURBS surfaces: head, trunk, leg, arm and foot are each one cubic tensor-product surface, drawn by a small net of control points.
Slim, calm, neither male nor female; the back is a plain flat face. x sideways, h above the bed, z along the body."""
import numpy as np,math
from scipy.interpolate import BSpline,PchipInterpolator as PI
from scipy.ndimage import map_coordinates,spline_filter
def smax(a,b,k): h=np.maximum(k-np.abs(a-b),0)/k; return np.maximum(a,b)+h*h*k*.25
def smin(a,b,k): return -smax(-a,-b,k)
# ---- control nets. one row = one ring of 12 points round the limb:
#  position, centre x, half width a, half width of the flat back e, back b (below 0: pressed into the bed), front f, front corner c (share of a), weight of the corners w
TORSO=((72,0,11.6,2.4,-.9,12.2,.52,1.),(78,0,13.5,2.8,-.9,12.8,.52,1.),(84,0,14.3,3.2,-.9,13.1,.52,1.),(90,0,14.5,3.4,-.9,13.4,.52,1.),(96,0,13.6,3.5,-.9,14.0,.52,1.),(102,0,11.8,3.5,-.9,14.9,.52,1.),(107,0,11.5,3.8,-.9,15.5,.52,1.),(113,0,12.6,4.4,-.9,16.9,.52,1.),
 (119,0,13.6,6.2,-.9,17.3,.47,1.),(125,0,13.8,6.6,-.9,16.,.45,1.),(130,0,13.0,6.,-.9,13.9,.46,1.),(133.5,0,11.0,4.6,-.9,12.5,.5,1.),(136.,0,8.2,2.8,-.9,11.8,.55,1.),(140,0,6.5,2.2,-.9,11.4,.55,1.))
LEG=((0,10.3,4.2,1.8,-.8,8.6,.54,1.),(7,10.3,4.35,1.9,-.8,8.7,.54,1.),(14,10.2,3.8,1.8,-.8,8.3,.54,1.),(22,10.0,4.35,1.9,-.8,9.4,.53,1.),(31,9.6,5.3,2.2,-.8,10.9,.53,1.),(40,9.4,5.35,2.6,-.8,11.1,.53,1.),(48,9.3,5.25,2.8,-.8,10.8,.54,1.),(56,8.9,5.6,2.9,-.8,11.6,.55,1.),(65,8.5,6.1,3.,-.9,12.7,.56,1.),(74,8.1,6.5,3.1,-.9,13.1,.55,1.),(83,7.9,6.65,3.2,-.9,12.2,.54,1.),(90,7.9,6.65,3.2,-.9,12.0,.54,1.),(99,7.9,6.6,3.2,-.9,12.0,.54,1.))
ARM=((54,15.9,3.0,1.6,-.7,6.2,.56,1.),(70,15.9,3.0,1.6,-.7,6.2,.56,1.),(81,16.0,3.35,1.7,-.7,6.4,.56,1.),(89,16.15,3.75,1.9,-.7,7.1,.54,1.),(97,16.2,4.3,2.1,-.7,8.,.56,1.),(104,16.0,4.5,2.3,-.7,8.6,.57,1.),(111,15.3,4.75,2.3,-.7,9.0,.57,1.),(118,14.5,5.15,2.5,-.8,9.6,.57,1.),(124,13.8,5.9,2.8,-.9,10.6,.56,1.),(129,13.6,5.7,2.6,-.8,10.4,.56,1.),(133,13.6,4.2,2.,-.3,9.,.56,1.),(138,13.6,2.,1.3,.5,6.5,.56,1.))
#  the head closes at both ends: its first and last two rows share one height
HEAD=((131.4,0,.02,.01,9.6,9.62,.56,1.),(131.4,0,2.9,1.4,6.,13.6,.54,1.),(133.6,0,5.0,2.2,2.2,15.9,.5,1.),(137.5,0,6.0,2.5,-.6,16.4,.5,1.),(142,0,6.7,2.7,-.9,16.4,.5,1.),(146.5,0,6.55,2.5,-.6,15.7,.5,1.),(150.3,0,4.9,2.,1.,13.4,.52,1.),(151.5,0,2.3,1.,3.8,10.2,.54,1.),(151.5,0,.02,.01,7.2,7.22,.54,1.))
#  the foot runs forward along h: position, 0, half width, half width of the sole, sole, instep, corner, weight
FOOT=((-4,0,3.4,2.5,-1.5,9.6,.6,1.),(0,0,3.6,2.7,-1.5,9.6,.6,1.),(5,0,4.1,3.1,-1.5,9.6,.6,1.),(10,0,4.3,3.4,-1.5,7.9,.6,1.),(15,0,4.7,3.8,-1.5,5.5,.6,1.),(20,0,4.9,4.,-1.5,3.9,.6,1.),(24.6,0,3.9,3.1,-1.4,2.9,.6,1.),(24.8,0,.02,.01,.4,.42,.6,1.))
def ring(r):      # 12 control points (x, y, weight), from the middle of the back round to the front and back again
    _,cx,a,e,b,f,c,w=r; m=min(b+(a-e)*1.05,b+.45*(f-b)); q=b+.62*(f-b)
    P=[(0,b,1),(e,b,1),(a,m,w),(a,q*.5+m*.5,1),(a,q,1),(a*c,f,w),(0,f,1)]; return np.array([(cx+x,y,v) for x,y,v in P]+[(cx-x,y,v) for x,y,v in P[-2:0:-1]])
class Loft:
    """a cubic NURBS surface (periodic round, clamped along) and its signed distance, looked up in polar coordinates"""
    def __init__(s,T,S=.2,A=720):
        s.net=np.array([ring(r) for r in T]); s.pos=np.array([r[0] for r in T],float); n,m=len(T),12; s.kv=np.r_[[0]*4,np.linspace(0,1,n-2)[1:-1],[1]*4]; s.ku=np.arange(-3,m+4.)
        v=np.unique(np.r_[np.linspace(0,1,2400),np.linspace(0,.03,400),np.linspace(.97,1,400)]); BV=BSpline.design_matrix(np.clip(v,0,1-1e-12),s.kv,3).toarray(); ax=BV@s.pos; s.z0,s.z1=ax[0],ax[-1]; ax=np.maximum.accumulate(ax+np.arange(len(ax))*1e-9)
        u=np.linspace(0,m,361)[:-1]; ext=np.concatenate([s.net,s.net[:,:3]],1); BU=BSpline.design_matrix(u,np.arange(-3,m+4.),3).toarray()      # wraps round
        H=np.concatenate([ext[...,:2]*ext[...,2:],ext[...,2:]],-1); C=np.einsum('vi,uj,ijk->vuk',BV,BU,H); C=C[...,:2]/C[...,2:]; s.pts=C; s.ax=ax
        s.Z=np.arange(s.z0,s.z1+S,S); s.S=S; s.A=A; cen=C.mean(1); th=np.linspace(-np.pi,np.pi,A+1); R=np.empty((len(v),A+1))
        for i in range(len(v)):
            d=C[i]-cen[i]; t=np.unwrap(np.arctan2(d[:,1],d[:,0])); r=np.hypot(*d.T); o=1 if t[-1]>t[0] else -1; t=t[::o]; r=r[::o]; R[i]=np.interp(th,np.r_[t-2*np.pi,t,t+2*np.pi],np.r_[r,r,r])
        k=np.interp(s.Z,ax,np.arange(len(v))); i=np.clip(k.astype(int),0,len(v)-2); w=(k-i)[:,None]; s.R=(R[i]*(1-w)+R[i+1]*w).astype(np.float32); s.c=(cen[i]*(1-w)+cen[i+1]*w).astype(np.float32)
        Rz,Rt=np.gradient(s.R,S,2*np.pi/A); s.N=np.minimum(np.sqrt(1+(Rt/np.maximum(s.R,.3))**2+Rz**2),12.).astype(np.float32); s.W=np.concatenate([s.R[:,-7:-1],s.R,s.R[:,1:7]],1); s.F=spline_filter(s.W,order=3,output=np.float32)
    def __call__(s,x,y,z):
        x,y,z=np.broadcast_arrays(x,y,z); k=np.clip((z-s.z0)/s.S,0,len(s.Z)-1); i=np.clip(k.astype(np.int32),0,len(s.Z)-2); w=(k-i).astype(np.float32); cx=s.c[i,0]*(1-w)+s.c[i+1,0]*w; cy=s.c[i,1]*(1-w)+s.c[i+1,1]*w; dx,dy=x-cx,y-cy; r=np.hypot(dx,dy)
        t=(np.arctan2(dy,dx)+np.pi)/(2*np.pi)*s.A; q=np.stack([k,t+6]); R=map_coordinates(s.F,q,order=3,prefilter=False,mode='nearest'); N=map_coordinates(s.N,np.stack([k,t]),order=1,mode='nearest'); d=(r-R)/N; out=np.maximum(s.z0-z,z-s.z1); return np.where(out>0,np.maximum(d,out),d).astype(np.float32)
def _made():      # the lookup tables are kept between runs, under a name made from the drawing and this code
    import hashlib,pickle,os; d=os.path.join(os.path.dirname(os.path.abspath(__file__)),'build'); os.makedirs(d,exist_ok=True); src=open(os.path.abspath(__file__)).read().split('# ---- use')[0]; f=os.path.join(d,'shape_'+hashlib.md5(src.encode()).hexdigest()[:10]+'.pkl')
    if os.path.exists(f): D=pickle.load(open(f,'rb'))
    else:
        D=[Loft(a).__dict__ for a in(TORSO,LEG,ARM,HEAD,FOOT)]; t=f+str(os.getpid()); pickle.dump(D,open(t,'wb')); os.replace(t,f)
    o=[]
    for q in D: L=Loft.__new__(Loft); L.__dict__.update(q); o.append(L)
    return o
# ---- use
T_,L_,A_,H_,F_=_made()
def guard(d,x,h,z,F,T,k=.9):
    """a rounded back that still prints: it leaves the bed at 30 degrees and steepens to 45"""
    P=np.array(T,float); cx=np.interp(z,P[:,0],P[:,1]); e=np.abs(x-cx)-np.interp(z,P[:,0],P[:,3]); u=np.maximum(F[0]-z,z-F[1]); q=np.where((e>0)&(u>0),np.hypot(e,u),np.maximum(e,u)); p=np.clip(q,0,5.); f=np.where(q<5,.56*q+.044*p*p,3.9+(q-5)); sl=.56+.088*p; return smax(d,((f-.4-h)/np.sqrt(1+sl*sl)).astype(np.float32),k)
# the line of the back seen from the side (z, height over the bed): seat, small of the back, shoulder blades, nape, skull; fold under the seat, calf, heel
B_TORSO=((89,0),(92,.15),(97,1.7),(102.3,2.9),(106.5,1.7),(110.5,.3),(113.5,0),(122,0),(126,.35),(130,1.15),(134,2.0),(141,2.2))
B_HEAD=((129,1.6),(132.8,1.3),(136.2,.5),(138.5,0),(143,0),(153,0))
B_LEG=((0,0),(8,0),(12,1.1),(14.5,1.2),(19,.3),(22,0),(40,0),(70.5,0),(73,.3),(76,1.0),(79.2,.3),(82,0),(99,0))
def line(d,h,z,B,k=.9):
    P=np.array(B,float); f=PI(P[:,0],P[:,1]); u=np.clip(z,P[0,0],P[-1,0]); b=f(u); s=f.derivative()(u); return smax(d,((b-.4-h)/np.sqrt(1+s*s)).astype(np.float32),k)
def furrow(d,x,h,z):      # the line of the spine: a shallow groove, widest and deepest in the small of the back
    w=np.interp(z,(112,116,121,127,133,137),(0,.25,.4,.4,.3,0)); return smax(d,(w*np.exp(-(x/1.5)**2)-.15-h).astype(np.float32)*np.float32(.9),.35)
def torso(x,h,z): return line(furrow(guard(smax(T_(x,h,z),76.5-z,3.),x,h,z,(79,137),TORSO),x,h,z),h,z,B_TORSO)
def leg(x,h,z,bed=True): d=smax(L_(x,h,z),z-95.,3.); return line(guard(d,x,h,z,(4,93),LEG),h,z,B_LEG,.6) if bed else d
def head(x,h,z): return line(guard(H_(x,h,z),x,h,z,(136.5,146.),HEAD,1.3),h,z,B_HEAD)
def body(x,h,z):
    x,h,z=[np.asarray(v,np.float32) for v in(x,h,z)]; X=np.abs(x); lo,hi=float(z.min()),float(z.max()); d=torso(x,h,z) if hi>70 else None
    if lo<100: l=leg(x if x.min()>-3 else X,h,z); d=l if d is None else smin(d,l,1.2)
    return np.asarray(d,np.float32)
def arm(x,h,z): return guard(A_(x,h,z),x,h,z,(62,131),ARM).astype(np.float32)
def foot(x,h,z,c,out=5.):      # drawn straight ahead, turned out a little
    t=math.radians(out); dx=x-c[0]; H=c[1]+(h-c[1])*math.cos(t)+dx*math.sin(t); X=dx*math.cos(t)-(h-c[1])*math.sin(t); return F_(X,z,H)

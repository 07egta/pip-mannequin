"""Jointed figure from the outer form: every part is a field on a grid, and every clearance is the volume the neighbour really sweeps."""
import numpy as np,math,ctypes,os,sys,time,json,trimesh,manifold3d as m3
from scipy.ndimage import map_coordinates,spline_filter,gaussian_filter
from skimage.measure import marching_cubes
from spec import *
M=m3.Manifold; S=float(os.environ.get('ST','.25')); HERE=os.path.dirname(os.path.abspath(__file__))
from common import clib,FIG,W as WORK
LIB=clib('sw')
c_,s_=lambda a:math.cos(math.radians(a)),lambda a:math.sin(math.radians(a))
def smax(a,b,k):      # the even polynomial meets |d| up to its 3rd derivative: shapes join with G3 continuity. 1.6 keeps the depth of the older blends
    k=1.6*k; d=a-b; u=np.clip(d/k,-1,1)**2; return np.where(np.abs(d)<k,.5*(a+b)+k/32*(5+u*(15+u*(u-5))),np.maximum(a,b))
def fade(t): t=np.clip(t,0,1); return t**4*(35-84*t+70*t*t-20*t**3)      # 0 to 1, flat up to the 3rd derivative at both ends
def smin(a,b,k): return -smax(-a,-b,k)
class G:
    def __init__(g,x0,x1,h0,h1,z0,z1,S_=None):
        g.S=S_ or S; g.o=np.array([math.floor(x0/g.S)*g.S,h0,z0],float); g.n=[int(math.ceil((b-a)/g.S))+1 for a,b in((g.o[0],x1),(h0,h1),(z0,z1))]
        g.x,g.h,g.z=np.meshgrid(*[(g.o[i]+g.S*np.arange(g.n[i])).astype(np.float32) for i in range(3)],indexing='ij',sparse=True)
    def pts(g,k): return np.c_[tuple(np.broadcast_to(a,g.n)[k] for a in(g.x,g.h,g.z))]
D=np.load(WORK+'body.npz'); BO,BH=D['o'],.3; SF=spline_filter(np.clip(D['s'],-9,9).astype(np.float32),order=5,output=np.float32)
def body(x,h,z):
    x,h,z=np.broadcast_arrays(np.abs(x),h,z); c=np.stack([(x-BO[0])/BH,(h-BO[1])/BH,(z-BO[2])/BH]).reshape(3,-1).astype(np.float32); o=np.empty(c.shape[1],np.float32)
    from concurrent.futures import ThreadPoolExecutor as T
    N=400000
    def f(i): o[i:i+N]=map_coordinates(SF,c[:,i:i+N],order=5,prefilter=False,mode='nearest')
    with T(4) as p: list(p.map(f,range(0,len(o),N)))
    return o.reshape(x.shape)
# ---- rotations as 3x4 in (x,h,z): fx = about the sideways axis (+: lower end forward), rh = about the bed normal (+: lower end to +x), tz = about the body axis
def R3(R,c): c=np.array(c,float); return np.c_[R,c-R@c]
def Fx(a): return np.array([[1,0,0],[0,c_(a),-s_(a)],[0,s_(a),c_(a)]])
def Rh(a): return np.array([[c_(a),0,-s_(a)],[0,1,0],[s_(a),0,c_(a)]])
def Tz(a): return np.array([[c_(a),-s_(a),0],[s_(a),c_(a),0],[0,0,1]])
inv=lambda A:np.c_[A[:,:3].T,-A[:,:3].T@A[:,3]]
def sweep(P,f,g,Ms):
    """smallest distance from each point to a solid (field f on g) that takes every placement in Ms"""
    f=np.ascontiguousarray(np.broadcast_to(f,g.n),np.float32); P=np.ascontiguousarray(P,np.float32); Q=np.ascontiguousarray([inv(m) for m in Ms],np.float32); v=np.empty(len(P),np.float32); p=lambda a:a.ctypes.data_as(ctypes.c_void_p)
    N=np.asarray(g.n,np.int32); o=np.asarray(g.o,np.float32); LIB.sweep(ctypes.c_long(len(P)),p(P),p(f),p(N),p(o),ctypes.c_float(g.S),len(Ms),p(Q),p(v)); return v
bed=lambda h:.30*np.clip(1-h/.42,0,1.6)       # seams open wider at the first layers
def carve(pf,g,cf,gc,Ms,gap=SG,slack=.12,reach=99.,c=(0,0,0),k=.3,lim=2.,low=True,Mp=None):
    """parent field minus everything the child sweeps (+slack), and minus the child as printed (+gap)"""
    pf=np.broadcast_to(pf,g.n).astype(np.float32); a=pf<lim
    if reach<99: a&=((g.x-c[0])**2+(g.h-c[1])**2+(g.z-c[2])**2)<reach**2
    P=g.pts(a); cf=np.maximum(np.broadcast_to(cf,gc.n),-gc.h) if low else cf
    w=sweep(P,cf,gc,Ms)-slack; P0=P.copy(); P0[:,1]=np.maximum(P0[:,1],.0); s=sweep(P0,cf,gc,[R3(np.eye(3),c) if Mp is None else Mp])-gap-bed(P[:,1]); o=pf.copy(); o[a]=smax(pf[a],-np.minimum(w,s),k); return o
# ---- solids of revolution (x right, y=-h, z up)
def arc(c,r,a0,a1,n=40): A=np.radians(np.linspace(a0,a1,n)); return [(c+r*math.cos(t),r*math.sin(t)) for t in A]
def revh(pts,c,n=160):  # profile (h, radius) turned about the bed normal through c
    p=np.array(pts,float); q=np.c_[p[:,1],p[:,0]]; cs=m3.CrossSection([q]); cs=cs if cs.area()>0 else m3.CrossSection([q[::-1]]); return M.revolve(cs,n).rotate((90,0,0)).translate((c[0],0,c[2]))
def along(a,b,r0,r1,n=96):  # cone frustum from a to b, points (x,h,z)
    a,b=np.array([a[0],-a[1],a[2]],float),np.array([b[0],-b[1],b[2]],float); d=b-a; L=np.linalg.norm(d); d/=L; q=M.cylinder(L,r0,r1,n); ax=np.cross([0,0,1],d); sn=np.linalg.norm(ax)
    if sn>1e-9:
        ax/=sn; K=np.array([[0,-ax[2],ax[1]],[ax[2],0,-ax[0]],[-ax[1],ax[0],0]]); R=np.eye(3)+sn*K+(1-d[2])*K@K
    else: R=np.diag([1,1,1.]) if d[2]>0 else np.diag([1,-1,-1.])
    return q.transform(np.c_[R,a])
def vee(c,r,t,base): h=c[1]; return [(h-t-.01,base),(h-t+(0),base),(h,base+t),(h+t,base)]
def bumps(j,hole):
    """studs round the ball's waist, each loose in a pocket of its own as printed. Steep sides: a small turn and the stud has left its pocket for good, its blunt tip pressed on the cup"""
    c,r,o=j['c'],j['r'],[]; e=SG+BITE; b=j.get('stud',.8); q=BITE+.06
    for t in j['grip']:
        if not hole: t+=j.get('printed',0)
        u=(c_(t),s_(t)); P=lambda d:(c[0]+u[0]*d,c[1],c[2]+u[1]*d)
        if hole: o.append(along(P(r-.5),P(r+e+SG),b+SG,b+SG,40))
        else: o+=[along(P(r-.5),P(r+e-q),b,b,40),along(P(r+e-q),P(r+e),b,b-q,40)]
    return M.batch_boolean(o,m3.OpType.Add)
def ball(j,grip=True):
    c,r,f=j['c'],j['r'],j['foot']; h=c[1]; q=revh([(0,0),(0,f)]+arc(h,r,135,0),c)
    if grip and not NOGRIP: q+=bumps(j,0)
    if grip and not NOGRIP and 'hold' in j: q+=holdstud(j,0)
    return q
def holdstud(j,hole):
    """one stud on the pole of the ball. It runs free in a groove from -4 deg to `stop`; there the groove ends, and only a push lifts the stud over the edge"""
    c,r,b,e=j['c'],j['r'],.6,SG+j['hold']; q=j['hold']+.03; P=lambda d:(c[0],c[1],c[2]+d); F=np.diag([1,-1,1.])
    if not hole: return along(P(r-.5),P(r+e-q),b,b,40)+along(P(r+e-q),P(r+e),b,b-q*.6,40)
    at=lambda t,w:along(P(r-.5),P(r+e+SG),w,w,40).transform((lambda A:np.c_[F@A[:,:3]@F,F@A[:,3]])(R3(Fx(t),c)))
    return M.batch_hull([at(-4,b+SG),at(0,b+SG),at(j['stop']-1.2,b)])
NOGRIP=os.environ.get('GRIP')=='0'      # plain joints, to test that nothing else touches
def cup(j,grip=True):
    c,r,f=j['c'],j['r'],j['foot']; h=c[1]; C=r+SG; t=.4*C; top=h+C*1.41421-t+SGZ-SG; q=revh([(-1,0),(-1,f+.28+SG),(0,f+.28+SG)]+arc(h,C,135,45)+[(top,t),(top,0)],c)
    if grip and not NOGRIP: q+=bumps(j,1)
    if grip and not NOGRIP and 'hold' in j: q+=holdstud(j,1)
    return q
def rev_dist(x,r,P):    # distance to a solid turned about an axis; P = (along, radius), runs on at both ends
    P=((-40,P[0][1]),)+tuple(P)+((40,P[-1][1]),); d=None
    for (a,ra),(b,rb) in zip(P,P[1:]):
        L2=(b-a)**2+(rb-ra)**2; t=np.clip(((x-a)*(b-a)+(r-ra)*(rb-ra))/L2,0,1); e=np.hypot(x-a-t*(b-a),r-ra-t*(rb-ra)); d=e if d is None else np.minimum(d,e)
    return np.where(r>np.interp(x,*zip(*P)),d,-d).astype(np.float32)
def sph(g,c,R): return np.sqrt((g.x-c[0])**2+(g.h-c[1])**2+(g.z-c[2])**2)-R
def sideaxle(j):
    c=j['c']; A=j['axle']; return M.batch_boolean([along((a[0],c[1],c[2]),(b[0],c[1],c[2]),a[1],b[1]) for a,b in zip(A,A[1:])],m3.OpType.Add)
def sideslot(g,j,a0,a1,e=.40,n=26):     # room for the axle while the limb turns about the bed normal
    q=j['c']; v=None
    for a in np.linspace(a0,a1,n):
        t=math.radians(a); X,Z=g.x-q[0],g.z-q[2]; x=q[0]+X*math.cos(t)+Z*math.sin(t); z=-X*math.sin(t)+Z*math.cos(t); f=np.maximum(rev_dist(x,np.hypot(g.h-q[1],z),j['axle'])-e,x-q[0]-.5); v=f if v is None else smin(v,f,.3)
    return v
def sector(h,z,c,a0,a1):   # wedge between two angles, degrees from the front, up positive (a0>a1)
    m=math.radians((a0+a1)/2); w=math.radians(abs(a0-a1)/2); H_,Z=h-c[1],z-c[2]; r=np.hypot(H_,Z); a=np.abs((np.arctan2(Z,H_)-m+math.pi)%(2*math.pi)-math.pi)-w
    return np.where(np.abs(a)<math.pi/2,r*np.sin(np.clip(a,-math.pi/2,math.pi/2)),np.sign(a)*r)
# ---- hinges: the upper part is a round knuckle, the lower part a tongue in its slot. sg=+1 folds backward (knee, ankle), -1 forward (elbow)
def hinge_upper(g,j):
    c=j['c']; r=np.hypot(g.h-c[1],g.z-c[2]); k=r-j['R']
    if 'Rb' in j: t=np.clip((g.h-c[1]+.6)/2.,0,1); k=r-(j['Rb']+(j['R']-j['Rb'])*t*t*(3-2*t))      # a smaller knuckle at the back: the heel belongs to the foot
    u=np.minimum(k,c[2]-g.z)
    if 'ring' in j: u=smin(u,np.maximum((c[1]-g.h) if j['side']>0 else (g.h-c[1]),c[2]-j['ring']-g.z),1.2)      # on the closed side the seam runs level round the limb
    return u
def hinge_tongue(g,j,sg):
    c=j['c']; r=np.hypot(g.h-c[1],g.z-c[2]); far=j['R']+1.6; b=90+(90-j['bend']/2)-1.5 if j['bend']>90 else 90+44; f=j['front']+3
    w=sector(g.h,g.z,c,-f,-b) if sg>0 else sector(g.h,g.z,c,-(180-b),-(180-f)); p=smin(r-j['eye'],np.maximum(w,r-far),.5)
    return smax(np.abs(g.x-c[0])-j['wt']/2,p,.3)
def hinge_child(g,b,j,sg): u=hinge_upper(g,j); return np.minimum(smax(b,SG+.02-u,.5),smax(b,hinge_tongue(g,j,sg),.3)).astype(np.float32)
def hinge_parent(g,b,j): return smax(b,hinge_upper(g,j),.5)
def hinge_roof(g,j):    # roof of the slot, no flatter than 45 degrees except for a short bridge
    c=j['c']; C=j['eye']+SGZ; Y=g.h-c[1]; Z=np.abs(g.z-c[2]); k=np.maximum((Y+Z)/1.41421-C,Y-(C*1.41421-j['wf']*C)); return np.maximum(np.maximum(k,np.maximum(-Y,Z-C*.99)),np.abs(g.x-c[0])-j['wt']/2-SG)
def hinge_moves(j,sg,n=2.5): A=np.r_[np.arange(-j['back'],j['bend'],n),j['bend']]; return [R3(Fx(-sg*a),j['c']) for a in A]
def hinge_pins(j,lower):
    c=j['c']; o=[]; w=j['wt']/2
    for s in(1,-1):
        if lower: d=j['rc']+.414*SG+SGZ-SG; o.append(along((c[0]+s*(w+.3),c[1],c[2]),(c[0]+s*(w-j['hc']),c[1],c[2]),d+.3,d-j['hc']))
        else: p=w+SG; o+= [along((c[0]+s*p,c[1],c[2]),(c[0]+s*(p-j['hc']),c[1],c[2]),j['rc'],j['rc']-j['hc']),along((c[0]+s*(p+.6),c[1],c[2]),(c[0]+s*p,c[1],c[2]),j['rc'],j['rc'])]
    return M.batch_boolean(o,m3.OpType.Add)
CLICK=(.13,.26)      # depth and half width of a notch. Shallower than BITE: a little friction stays, so that nothing rattles
def hinge_grip(j,lower):
    if NOGRIP: return M()
    return hinge_grip_(j,lower)
def hinge_grip_(j,lower):    # small ridges on the tongue: loose in their grooves as printed, rubbing once the joint has turned
    c=j['c']; w=j['wt']/2; o=[]
    for z0,z1 in((c[2]+j['rc']+.5,c[2]+j['eye']-.15),(c[2]-j['eye']-1.,c[2]-j['rc']-.5)):
        if z1-z0<.5: continue
        for s in(1,-1):
            b,t=(w-.25,w+SG+BITE) if lower else (w+SG-.3,w+SG+BITE+1.42*SG); q=[(c[0]+s*b,-c[1]-(t-b)),(c[0]+s*t,-c[1]),(c[0]+s*b,-c[1]+(t-b))]; cs=m3.CrossSection([q]); cs=cs if cs.area()>0 else m3.CrossSection([q[::-1]]); e=0 if lower else max(.35,SG+.01)
            o.append(M.extrude(cs,z1-z0+2*e).translate((0,0,z0-e)))
            if not lower and j.get('click'):      # shallow notches every few degrees: the ridge drops in with a click
                d,hw=CLICK; f=c[0]+s*(w+SG); k=[(f-s*.3,-c[1]-hw*(1+.3/d)),(f+s*d,-c[1]),(f-s*.3,-c[1]+hw*(1+.3/d))]; cs=m3.CrossSection([k]); cs=cs if cs.area()>0 else m3.CrossSection([k[::-1]]); q=M.extrude(cs,z1-z0+.2).translate((0,0,z0-.1)); F=np.diag([1,-1,1.])
                for t in np.arange(j['click'],j['bend']-4,j['click']): A=R3(Fx(-j['side']*t),c); o.append(q.transform(np.c_[F@A[:,:3]@F,F@A[:,3]]))
    return M.batch_boolean(o,m3.OpType.Add) if o else M()
# ---- fields -> solids
def tomesh(f,g,tol=.008,both=False,whole=False):
    f=np.pad(np.broadcast_to(f,g.n).astype(np.float32),1,constant_values=3.); v,t,_,_=marching_cubes(f,0); v=(v-1)*g.S+g.o; v=np.c_[v[:,0],-v[:,1],v[:,2]]; m=trimesh.Trimesh(v,t,process=True)
    if m.volume<0: m.invert()
    q=M(m3.Mesh(np.asarray(m.vertices,np.float32),np.asarray(m.faces,np.uint32))); q=q.simplify(tol*.3).trim_by_plane((0,-1,0),.0)
    if both: q=q.trim_by_plane((1,0,0),.0007).translate((-.0007,0,0)); q=q+q.mirror((1,0,0))
    return biggest(q)
def biggest(q): d=q.decompose(); return max(d,key=lambda a:a.volume()) if len(d)>1 else q
def ease(f,g,sg,w): f=np.broadcast_to(f,g.n).astype(np.float32); return f+w*np.maximum(gaussian_filter(f,sg/g.S,mode='nearest')-f,0)
def calm(f,g,s,z0,z1,r=5.,R=6.):      # evens out the outer form between two heights: no bands where shapes were added; the small loss on a limb of radius R is given back
    f=np.broadcast_to(f,g.n).astype(np.float32); a=np.clip((g.z-z0)/r,0,1); b=np.clip((z1-g.z)/r,0,1); w=fade(a)*fade(b)
    k=np.flatnonzero((w.ravel()>0)); i,j=max(k[0]-int(3*s/g.S),0),min(k[-1]+1+int(3*s/g.S),g.n[2]); o=f.copy(); q=gaussian_filter(np.clip(f[:,:,i:j],-4,4),s/g.S,mode='nearest',truncate=3.); near=np.abs(f[:,:,i:j])<2.5; d=(q-s*s/(2*R)-f[:,:,i:j])*w[:,:,i:j]; o[:,:,i:j]+=np.where(near,d,0); return o
def curve(z,P,s=1.2):      # a profile through the given points, without corners
    P=np.array(P,float); t=np.arange(P[0,0]-12,P[-1,0]+12,.1); return np.interp(z,t,gaussian_filter(np.interp(t,P[:,0],P[:,1]),s/.1))
def tm(q): e=q.to_mesh(); return trimesh.Trimesh(np.asarray(e.vert_properties)[:,:3],np.asarray(e.tri_verts),process=False)
def lean_moves(c,fx,rh,turns,n=9,rings=(0,.5,1.)):
    """child placements: Fx between fx[0]..fx[1] and Rh between rh[0]..rh[1] inside one ellipse, spun about its own stem"""
    o=[]
    for t in turns:
        for r in rings:
            for a in np.arange(0,360,360/(4*n)) if r else(0,):
                p,q=r*c_(a),r*s_(a); o.append(R3(Fx(p*(fx[1] if p>0 else -fx[0]))@Rh(q*(rh[1] if q>0 else -rh[0]))@Tz(t),c))
    return o
def ankle_moves(turns=(0,),**k): a=J['ankle']; return lean_moves(a['c'],(-a['bend'],a['back']),(-a['side'][1],-a['side'][0]),turns,**k)
def wrist_moves(turns=(0,),**k): a=J['wrist']; return lean_moves(a['c'],(-a['dev'],a['dev']),(-a['flex'],a['flex']),turns,**k)
def leans(j,n=8,turns=(0,)):  # forward/back and side bend inside one ellipse, for each turn
    o=[]; 
    for t in turns:
        for r in(0,.5,1.) if len(turns)>1 else np.linspace(0,1,5):
            for a in np.arange(0,360,360/(4*n)) if r else(0,):
                f=r*math.cos(math.radians(a)); s=r*math.sin(math.radians(a))*j['side']; f=f*(j['nod'][1] if f>0 else -j['nod'][0]); k=1-.45*abs(t)/j['turn']; o.append(R3(Tz(t)@Fx(-f*k)@Rh(s*k),j['c']))
    return o

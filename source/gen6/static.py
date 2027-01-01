"""one-piece static figures from the same body field; flat back on the bed, poses stay in the back plane"""
import sys,math,numpy as np,trimesh,manifold3d as m3
sys.path[:0]=['/home/claude/mh','/home/claude/cad-9f56/gen6']
import fsplit as F
exec(open('/home/claude/cad-9f56/gen6/pack.py').read().split('# ---- figure plate')[0])
from scipy.ndimage import map_coordinates
S=.25; F.S=S
XM=72 if 'B' in sys.argv[1:] else 48; OV,K=(1.6,3.0) if 'B' in sys.argv[1:] else (0,1.4)   # wave: wider grid, softer joins
g=F.Grid(-34 if 'B' in sys.argv[1:] else -XM,XM,-.45,29,-.6,178); x,h,z=[a.astype(np.float32) for a in g.full()]
ax=np.abs(x)
# feet as on the jointed figure: toes out, broader forefoot
wt=np.clip((7.2-z)/2.7,0,1); fw=np.clip((h-7)/10,0,1); xs=9.6+(ax-.12*np.maximum(h-5,0)*wt-9.6)/(1+.14*fw*wt)
b=F.body(np.where((z<7.2)&(h>5),xs*np.where(x<0,-1,1),x).astype(np.float32),h,z)
b=np.maximum(b,-3).astype(np.float32); del wt,fw,xs
J={k[2:]:F.d[k] for k in F.d.files if k.startswith('J_')}
def P(k,s): return np.array([s*J[k][0],J[k][2]])
def segd(a,c):
    d=c-a; t=np.clip(((x-a[0])*d[0]+(z-a[1])*d[1])/d.dot(d),0,1); return np.hypot(x-a[0]-t*d[0],z-a[1]-t*d[1]).astype(np.float32)
X=x[:,0,0]; Z=z[0,0,:]
def segments():
    """arm segments: everything outside the line shoulder..armpit..hand is arm"""
    out={}
    for s,n in((1,'r'),(-1,'l')):
        lim=np.interp(z,[60,75,90,100,108,118,124,131,140],[17.0,17.0,16.8,15.0,13.4,12.6,12.6,15.0,19.0]).astype(np.float32)
        out[n]=np.maximum(lim-s*x, np.maximum(z-134,62-z))   # negative inside the arm
    return out
def sample(f,px,pz):
    return map_coordinates(f,[((px-g.o[0])/S).ravel(),((h-g.o[1])/S).ravel(),((pz-g.o[2])/S).ravel()],order=1,mode='constant',cval=9.).reshape(f.shape).astype(np.float32)
def inv(px,pz,c,a):  # point as seen by a part turned by a degrees in the x-z plane about c
    t=math.radians(-a); X_,Z_=px-c[0],pz-c[1]; return c[0]+X_*math.cos(t)-Z_*math.sin(t), c[1]+X_*math.sin(t)+Z_*math.cos(t)
def fwd(p,c,a):
    t=math.radians(a); v=p-c; return c+np.array([v[0]*math.cos(t)-v[1]*math.sin(t), v[0]*math.sin(t)+v[1]*math.cos(t)])
def pose(arms):
    """arms: {'r':(shoulder,elbow) degrees, + = raise away from the body on that side}"""
    if not arms: return b
    A=segments(); rest=b.copy(); parts=[]
    for n in arms: rest=F.smax(rest,-A[n],1.0).astype(np.float32)
    for n,(sa,ea) in arms.items():
        s=1 if n=='r' else -1; sh,el=P('shoulder',s),P('elbow',s); arm=F.smax(b,A[n],.4)
        low=np.maximum(arm,z-el[1]-OV).astype(np.float32); up=np.maximum(arm,el[1]-OV-z).astype(np.float32)
        u=sample(up,*inv(x,z,sh,s*sa))
        e2=fwd(el,sh,s*sa); px,pz=inv(x,z,e2,s*ea); px,pz=inv(px,pz,sh,s*sa); l=sample(low,px,pz)
        ball=lambda c,r:(np.sqrt((x-c[0])**2+(h-4.2)**2+(z-c[1])**2)-r).astype(np.float32)
        parts+= [F.smin(F.smin(u,l,1.2),ball(e2,3.9),2.0), F.smin(u,ball(sh+np.array([-s*1.1,1.0]),3.2),2.4)]
    for p in parts: rest=F.smin(rest,p,K).astype(np.float32)
    return rest
def build(field):
    v,t,_,_=F.marching_cubes(np.pad(field,1,constant_values=3.),0); v=(v-1)*S+g.o; v=np.c_[v[:,0],-v[:,1],v[:,2]]
    m=trimesh.Trimesh(v,t,process=True)
    if m.volume<0: m.invert()
    q=max(man_t(m).decompose(),key=lambda a:a.volume()).simplify(.012)
    return finish(q)
def finish(q):
    a=math.radians(3.5); q=q.trim_by_plane((0,-1,0),.004).translate((0,.004,0)).trim_by_plane((0,math.sin(a),math.cos(a)),0)
    return max(q.decompose(),key=lambda a:a.volume())
def report(name,q):
    t=tm(q); a=math.radians(3.5); st=t.copy(); st.apply_transform(trimesh.transformations.rotation_matrix(a,[1,0,0])); st.apply_translation((0,0,-st.bounds[0][2]))
    from scipy.spatial import ConvexHull
    pts=st.vertices[st.vertices[:,2]<.15][:,:2]; hu=ConvexHull(pts); c=st.center_mass
    margin=min(-(e[0]*c[0]+e[1]*c[1]+e[2]) for e in hu.equations)
    bed=onback(q); tb=tm(bed); n=tb.face_normals; cz=tb.triangles_center[:,2]
    over=float(tb.area_faces[(n[:,2]<-math.cos(math.radians(40)))&(cz>.3)].sum())
    write(R+f'variants/{name}.3mf',[(name,[(name,bed)])])
    print(name,'shells',len(t.split(only_watertight=False)),'watertight',t.is_watertight,'stand margin mm',round(float(margin),1),'tip deg',round(math.degrees(math.atan(margin/c[2])),1),'overhang mm2',round(over,1),'first layer contact mm2',round(float(tb.area_faces[(n[:,2]<-.99)&(cz<.05)].sum())))
    return st
import gc
which=sys.argv[1]
if which=='B': report('static_B_wave',build(pose({'r':(100,35)})))
if which=='C': report('static_C_hand_on_hip',build(pose({'r':(32,-78),'l':(32,-78)})))
if which=='D':
    import fast_simplification
    t=tm(build(pose({}))); v,f=fast_simplification.simplify(t.vertices.astype(np.float32),t.faces,target_count=3200)
    lm=man_t(trimesh.Trimesh(v,f)); assert lm.volume()>0,lm.status()
    report('static_D_faceted',finish(lm))

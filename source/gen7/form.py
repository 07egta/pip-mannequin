"""The mannequin's outer form: MakeHuman (CC0) -> calm androgynous surface -> laid on its back on narrow contact strips."""
import numpy as np,trimesh,math,sys
from common import W as WORK
from body import posed,W_,base
from scipy.sparse import coo_matrix
from scipy import ndimage as nd
from scipy.interpolate import PchipInterpolator as PI
from field import Grid,man,tm,M
import shapely
from shapely.geometry import Polygon
H=.3; AO=12.
def prof(k,v,s=3.):
    t=np.arange(-20,190,.5); y=nd.gaussian_filter1d(PI(k,v)(np.clip(t,k[0],k[-1])),s/.5); return lambda q:np.interp(q,t,y)
def ramp(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def source(gender=.62,muscle=.5,weight=.24):
    Q,T,J,qd,_=posed(gender=gender,muscle=muscle,weight=weight,arm=AO); n=len(Q); w=np.zeros(n)
    for b,l in W_.items():
        if b[:-2] in('upperarm01','upperarm02','lowerarm01','lowerarm02','wrist') or b.startswith(('finger','metacarpal')):
            for i,a in l: w[i]+=a
    e=np.concatenate([qd[:,[0,1]],qd[:,[1,2]],qd[:,[2,3]],qd[:,[3,0]]]); e=e[e[:,0]!=e[:,1]]
    A=coo_matrix((np.ones(2*len(e)),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),shape=(n,n)).tocsr(); A.data[:]=1; g=np.maximum(np.asarray(A.sum(1)).ravel(),1)
    for _ in range(14): w=.5*w+.5*(A@w)/g
    return Q,T,J,w
def occupancy(Q,T,g):
    u=np.unique(T); r=-np.ones(len(Q),int); r[u]=np.arange(len(u)); v,f=Q[u],r[T]
    for _ in range(1): v,f=trimesh.remesh.subdivide_loop(v,f,iterations=1)
    m=trimesh.Trimesh(v,f); q=man(m); o=np.zeros(g.n,bool); px,ph=np.meshgrid(g.ax[0],g.ax[1],indexing='ij')
    for k,z in enumerate(g.ax[2]):
        cs=q.slice(float(z)+1e-4); a=np.zeros(px.shape,bool)
        for p in cs.to_polygons():
            P=Polygon(np.asarray(p)); P=P if P.is_valid else shapely.make_valid(P); a^=shapely.contains_xy(P,px,-ph)
        o[:,:,k]=a
    return o
dist=lambda o:((nd.distance_transform_edt(~o)-nd.distance_transform_edt(o))*H).astype(np.float32)
def sm(f,s): return nd.gaussian_filter(f,s/H,truncate=3,mode='nearest')
def resdf(f): # occupancy of f<0 with sub-voxel start
    o=f<0; d=dist(o); gr=np.sqrt(sum(a*a for a in np.gradient(f,H))); n=f/np.maximum(gr,.2); return np.where(np.abs(d)<1.2*H,np.clip(n,-1.2*H,1.2*H),d-np.sign(d)*.5*H).astype(np.float32)
closef=lambda f,r:dist(dist(f<r)<-r) if 0 else dist(~(dist(~(dist(f<0)<r))<r))
openf=lambda f,r:dist(dist(~(dist(f<0)<-r))>0) if 0 else dist(dist(dist(f<0)<-r)<r)

# ---- how the body lies on the bed: natural back line, minus how deep the bed cuts in
BACK=[(0,4.9),(5,4.9),(10,4.3),(15,4.5),(20,5.3),(25,6.6),(30,7.6),(35,7.9),(40,7.6),(45,6.8),(50,5.0),(55,4.6),(60,5.0),(65,5.3),(70,5.5),(75,6.2),(80,7.9),(85,8.8),(90,8.4),(95,5.9),(100,4.3),(105,4.7),(110,5.7),(115,6.5),(120,7.4),(125,7.5),(130,6.8),(135,4.9),(140,2.4),(145,3.1),(150,4.5),(155,4.7),(160,4.7)]
CUTIN=[(0,2.0),(5,1.7),(12,.6),(20,1.2),(33,2.1),(44,1.6),(50,1.0),(60,1.3),(72,1.6),(80,2.8),(86,3.6),(92,2.7),(100,1.2),(110,1.6),(121,2.1),(130,1.5),(137,.5),(142,1.),(150,2.),(160,2.)]
ARMB=[(60,1.4),(65,1.7),(70,2.4),(75,2.3),(80,1.3),(85,.6),(90,.9),(95,1.0),(100,1.2),(105,1.3),(110,2.2),(115,2.8),(120,3.3),(125,3.6),(130,3.6),(140,3.6)]
ARMC=[(60,.9),(75,1.0),(83,.7),(95,.9),(104,.9),(115,1.0),(140,1.1)]
DEEP=[(0,1),(64,1),(74,.97),(82,.92),(90,.92),(100,1.0),(112,.95),(122,.97),(135,1),(160,1)]      # front-back depth about the bed
# extra thickness (mm): a 160 mm print needs stouter limbs than a scaled person
LEG=prof([-5,2,7,13,20,33,46,56,70,84,160],[.3,.5,1.5,1.5,1.0,.5,1.0,.7,.35,.1,0],2.); ARM=prof([55,66,76,83,92,104,114,124,160],[.5,.55,.8,1.0,1.1,1.5,1.0,.4,.2],2.)
# contact pads: small flats where a joint needs its parts to start on the bed, and a narrow ridge in between. (z, centre x, half width)
S_LEG=[(0,10.2,4.4),(5,10.3,4.2),(13,10.3,3.7),(17,10.3,1.5),(33,10.3,1.5),(40,10.0,2.0),(43.5,9.8,4.5),(53,9.6,4.5),(58,9.5,1.9),(70,9.0,2.0),(76,8.6,3.0),(81,8.4,4.9),(93,8.3,4.9),(95,8.3,4.0)]
S_MID=[(88,0,1.5),(91,0,2.6),(99,0,2.8),(103,0,4.2),(112,0,4.2),(116,0,1.4),(118,0,.4)]
S_BACK=[(110,4.6,1.0),(116,5.8,1.5),(124,6.6,1.7),(130,5.6,1.4),(133,4.6,.8)]
S_HEAD=[(126,0,1.2),(133,0,2.0),(140,0,2.0),(144.5,0,4.2),(154.5,0,4.2),(157,0,2.6)]
S_ARM=[(64,1.0),(72,1.1),(82,1.0),(97,1.3),(100,3.2),(109,3.2),(113,1.6),(119,2.2),(122,4.5),(133.5,4.5)]
STEEP=.9
def line(P,z): P=np.array(P,float); return [PI(P[:,0],P[:,i])(np.clip(z,P[0,0],P[-1,0])) for i in range(1,P.shape[1])]
def make(verbose=True):
    Q,T,J,w=source(); z=Q[:,2].copy(); tr=prof(*zip(*BACK),2.)(z)-prof(*zip(*CUTIN),2.)(z); ar=prof(*zip(*ARMB),2.)(z)-prof(*zip(*ARMC),2.)(z)
    k=prof(*zip(*DEEP),2.)
    def lay(y,z,w):
        t=prof(*zip(*BACK),2.)(z)-prof(*zip(*CUTIN),2.)(z); a=prof(*zip(*ARMB),2.)(z)-prof(*zip(*ARMC),2.)(z); h=-(y-t); h=np.where(h>0,h*k(z),h); return h*(1-w)+(a-y)*w
    hq=lay(Q[:,1],z,w); Q[:,1]=-hq; J={n:np.array([p[0],float(lay(p[1],p[2],float(n in('elbow','wrist','knuckle')) if n!='shoulder' else .6)),p[2]]) for n,p in J.items()}
    g=Grid(-36.,36.,-3.,31.5,-3.,169.2,H)
    f=dist(occupancy(Q,T,g)); X,Y,Z=g.ax; x=np.abs(X)[:,None,None]; h=Y[None,:,None]; zz=Z[None,None,:]; mix=lambda a,b,t:a+(b-a)*t
    axx=23.5+(104.6-Z)*math.tan(math.radians(AO)); armm=ramp(-3.2,-1.8,x-(axx[None,None,:]-3.3))*(1-ramp(118,128,zz)); armm=np.where(zz<62,0,armm).astype(np.float32)
    # head: no face, no ears
    k0=int((134-Z[0])/H); hd=f.copy(); hd[:,:,k0:]=closef(openf(f[:,:,k0:],3.0),6.); t=ramp(137,141,zz); s=mix(f,hd,t)
    ch=closef(openf(f,3.),9.); t=ramp(98,106,zz)*(1-ramp(127,134,zz))*(1-armm)*ramp(5,8,h)*(1-ramp(13.5,16.5,x)); s=mix(s,ch,t)      # calm chest
    hn=closef(f,1.5); s=mix(s,hn,armm*(1-ramp(80,84,zz)))
    ft=closef(f,2.5); s=mix(s,ft,1-ramp(4,8,zz))
    s=s-(LEG(Z)[None,None,:]*(1-armm)*(1-t)+ARM(Z)[None,None,:]*armm).astype(np.float32); s=resdf(s)
    a=sm(s,1.5); b=sm(s,.8); c=sm(s,2.0); e=a; e=mix(e,b,armm); e=mix(e,sm(s,.55),armm*(1-ramp(76,82,zz))); e=mix(e,c,ramp(137,141,zz)); e=mix(e,sm(s,1.0),1-ramp(9,14,zz)); e=mix(e,c,ramp(72,80,zz)*(1-ramp(128,134,zz))*(1-armm)*ramp(7,10,h))
    return e.astype(np.float32),g,J
SHX,SHZ=16.2,126.5
armx=lambda Z:SHX+np.maximum(SHZ-Z,0)*math.tan(math.radians(AO))+np.interp(Z,[64,80,104,118],[1.6,1.3,.8,0])
def underside(s,g,J,axles=None):
    """lay the back on narrow strips and leave them at 45 degrees; then make sure that every layer rests on the one below"""
    X,Y,Z=g.ax; x=np.abs(X)[:,None]; z=Z[None,:]
    d=np.full(np.broadcast(x,z).shape,99.)
    for P in(S_LEG,S_MID,S_BACK,S_HEAD):
        P=np.array(P,float); cx,hw=np.interp(Z,P[:,0],P[:,1]),np.interp(Z,P[:,0],P[:,2]); e=np.abs(x-cx[None])-hw[None]; u=np.maximum(P[0,0]-z,z-P[-1,0]); d=np.minimum(d,np.where((e>0)&(u>0),np.hypot(e,u),np.maximum(e,u)))
    P=np.array(S_ARM,float); wa=np.interp(Z,P[:,0],P[:,1]); e=np.abs(x-armx(Z)[None])-wa[None]; u=np.maximum(P[0,0]-z,z-P[-1,0]); d=np.minimum(d,np.where((e>0)&(u>0),np.hypot(e,u),np.maximum(e,u))); d=nd.gaussian_filter(d,1.1/H)
    bev=(STEEP*d[:,None,:]-Y[None,:,None])*.72; s=smax(fill(s,g),bev.astype(np.float32),2.2)
    return s
def smax(a,b,k): h=np.maximum(k-np.abs(a-b),0)/k; return np.maximum(a,b)+h*h*k*.25
def sd2(f):
    m=f<0; d=nd.distance_transform_edt(~m)-nd.distance_transform_edt(m); d=np.where(d>0,d-.5,d+.5)*H; gx,gz=np.gradient(f,H); n=f/np.maximum(np.hypot(gx,gz),.25); return np.where(np.abs(d)<H,np.clip(n,-H,H),d)
def fill(s,g,slope=1.25,top=9.):
    k0=int(round((0-g.o[1])/H)); k1=int(round((top-g.o[1])/H)); s=s.copy(); up=sd2(s[:,k1])
    for k in range(k1-1,k0-1,-1):
        s[:,k]=np.minimum(s[:,k],up+slope*H); up=sd2(s[:,k])
    s[:,:k0]=s[:,k0:k0+1]; return s
def tomesh(s,g,cut=True):
    from field import mesh
    f=np.maximum(s,-g.ax[1][None,:,None]) if cut else s
    return mesh(f.astype(np.float32),g,.01)
def cached(new=False):
    import os
    if new or not os.path.exists(WORK+'raw.npz'): s,g,J=make(); np.savez(WORK+'raw.npz',s=s,**{'J_'+k:v for k,v in J.items()})
    d=np.load(WORK+'raw.npz'); return d['s'],Grid(-36.,36.,-3.,31.5,-3.,169.2,H),{k[2:]:d[k] for k in d.files if k[:2]=='J_'}
if __name__=='__main__':
    import time; t0=time.time(); s,g,J=cached('new' in sys.argv); print('field',time.time()-t0); u=underside(s,g,J); print(time.time()-t0)
    np.savez(WORK+'body.npz',s=u,raw=s,o=g.o,n=g.n,**{'J_'+k:v for k,v in J.items()}); print({k:v.round(1).tolist() for k,v in J.items()})
    q=tomesh(u,g); t=tm(q); t.export(WORK+'body.stl'); r=tm(tomesh(s,g,False)); print(t.bounds.round(1).tolist(),round(t.volume),'contact',round(t.area_faces[(t.face_normals[:,1]>.99)&(t.triangles_center[:,1]>-.05)].sum()))
    from ren import go
    go({'a':t},WORK+'form.png',[{}],[(0,2,(0,-8,80),172),(90,2,(0,-8,80),172),(150,8,(0,-8,80),172),(180,2,(0,-8,80),172)],W=430,H=950)

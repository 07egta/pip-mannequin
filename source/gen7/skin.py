"""The body as one calm surface, made the way the first figure was made (source/mh/print_skin.py): MakeHuman (CC0) -> posed -> smoothed distance field.
No cutting here: the whole body, back included. Axes (x, y, z), y = B is the first figure's bed plane."""
import sys,os,json,math,numpy as np,time
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(HERE,'..','gen7'))
import mh,body as mine
from common import MAKEHUMAN
from scipy.interpolate import PchipInterpolator as PI,CubicSpline
from scipy.sparse import coo_matrix
from scipy import ndimage as nd
W=os.path.join(HERE,'build',''); os.makedirs(W,exist_ok=True)
B=5.0; H=.3
from spec import AO
SHAPE=dict(fem=.70,muscle=.36,weight=.16,height=.95)
_human=mh.human
def human(*a,**k):
    s=SHAPE; V,F,G=_human(1-s['fem'],s['muscle'],s['weight']); hw=2*s['height']-1; D=mh.D+'targets/'
    for sx,w in(('male',1-s['fem']),('female',s['fem'])):
        m=s['muscle']; q=s['weight']
        for mn,mw in(('minmuscle',1-2*m),('averagemuscle',2*m)):
            for wn,ww in(('minweight',1-2*q),('averageweight',2*q)):
                p=f'macrodetails/height/{sx}-young-{mn}-{wn}-maxheight.target'
                if os.path.exists(D+p): mh.add(V,p,w*mw*ww*hw)
    return V,F,G
mine.human=human
def ss(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*t*(t*(6*t-15)+10)
def R(x,a,b): return ss(a,b,x).astype(np.float32)
def smooth1(k,v,s=4.): t=np.arange(-30,200,.5); return CubicSpline(t,nd.gaussian_filter1d(PI(k,v)(np.clip(t,k[0],k[-1])),s/.5))
S_=smooth1([-5,4,10,16,28,40,46,52,58,70,76,82,88,94,100,106,112,118,124,130,136,142,148,160],[.9,.9,1.4,1.1,-.6,-.8,-.1,1.5,1.6,1.0,.8,-.5,-2.0,-1.6,1.4,2.0,1.3,.3,-.7,-.5,1.0,2.0,2.1,2.1])
A_=smooth1([50,64,70,76,82,88,94,100,106,112,118,124,130,140],[3.2,3.2,2.0,3.0,4.6,5.1,5.0,4.8,4.7,3.8,3.1,2.9,2.4,1.2])
K_=smooth1([0,70,76,82,88,94,100,106,160],[1,1,.975,.89,.80,.825,.955,1,1],3.)
LEG=smooth1([-5,4,9,15,30,40,47,55,68,82,160],[.9,1.1,1.65,1.55,1.3,1.25,1.75,1.1,.25,.1,0],2.5)
ARM=smooth1([50,66,76,82,90,98,105,112,122,132,160],[.25,.25,.4,.7,.95,1.4,1.65,1.1,.35,.1,.1],2.)
HEAD=(2.6,5.0); CH=(5.0,14.0,4.4); HIPW=1.35
# ---- fields
import edt as _e      # pip install edt
def edt(m): return _e.edt(np.ascontiguousarray(m),parallel=2)*np.float32(H)
def dist(f): m=f<=0; d=edt(~m)-edt(m); return np.where(d>0,d-.5*H,d+.5*H).astype(np.float32)
def close(f,r): return dist(dist(dist(f)-r)+r)      # grow by r, then shrink by r
def openn(f,r): return dist(dist(dist(f)+r)-r)
def G(f,s): return nd.gaussian_filter(f,s/H,truncate=3.,mode='nearest')
def keep(g,s,w=4.): return s+G(np.clip(g-s,-3,3)*np.exp(-(g/3.)**2),w)/np.maximum(G(np.exp(-(g/3.)**2),w),.02)      # put back what the smoothing took away, on average
def occupancy(Q,T,ax):
    import trimesh,shapely; from shapely.geometry import Polygon; from field import man
    u=np.unique(T); r=-np.ones(len(Q),int); r[u]=np.arange(len(u)); v,f=trimesh.remesh.subdivide_loop(Q[u],r[T],iterations=1); q=man(trimesh.Trimesh(v,f)); X,Y,Z=ax; o=np.zeros([len(a) for a in ax],bool); px,py=np.meshgrid(X,Y,indexing='ij')
    for k,z in enumerate(Z):
        for p in q.slice(float(z)+1e-4).to_polygons():
            P=Polygon(np.asarray(p)); P=P if P.is_valid else shapely.make_valid(P); o[:,:,k]^=shapely.contains_xy(P,px,py)
    return o
def source():
    Q,T,J,qd,_=mine.posed(arm=AO); n=len(Q); wA=np.zeros(n)
    for b,l in mine.W_.items():
        if b[:-2] in('upperarm01','upperarm02','lowerarm01','lowerarm02','wrist') or b.startswith(('finger','metacarpal')):
            for i,w in l: wA[i]+=w
    e=np.concatenate([qd[:,[0,1]],qd[:,[1,2]],qd[:,[2,3]],qd[:,[3,0]]]); e=e[e[:,0]!=e[:,1]]
    A=coo_matrix((np.ones(2*len(e)),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),shape=(n,n)).tocsr(); A.data[:]=1; deg=np.maximum(np.asarray(A.sum(1)).ravel(),1)
    for _ in range(14): wA=.5*wA+.5*(A@wA)/deg
    return Q,T,J,wA
def _job(n): return JOBS[n]()
def make(log=print):
    t0=time.time(); Q,T,J,wA=source(); z=Q[:,2].copy(); yb=B+1.2; ft=1-ss(4,13,z)
    Q[:,1]=np.where(Q[:,1]<3,3+(Q[:,1]-3)*(1+.20*ft),Q[:,1]); cx=9.1+.10*np.maximum(0,-Q[:,1]); xa=np.abs(Q[:,0]); Q[:,0]=np.sign(Q[:,0])*(xa+(xa-cx)*.32*ft*(xa>1))
    Q[:,1]+=(1-wA)*S_(z)+wA*A_(z); k=K_(z)*(1-wA)+wA; Q[:,1]=yb+(Q[:,1]-yb)*k
    def sh(p,arm): y=p[1]+(A_ if arm else S_)(p[2]); return np.array([p[0],y if arm else yb+(y-yb)*K_(p[2]),p[2]])
    J={a:sh(v,a in('shoulder','elbow','wrist','knuckle')) for a,v in J.items()}
    u=np.unique(T); lo,hi=Q[u].min(0)-13,Q[u].max(0)+13; lo[0]=-12.9; lo=np.round(lo/H)*H; X,Y,Z=ax=[np.arange(lo[i],hi[i],H) for i in range(3)]
    o=occupancy(Q,T,ax); k=int((132-lo[2])/H); m=edt(edt(~o[:,:,k:])<1.2)>1.2; o[:,:,k:]|=np.stack([nd.binary_fill_holes(a) for a in m]); o[:,:,k:]=nd.binary_closing(np.pad(o[:,:,k:],4,mode='edge'),iterations=3)[4:-4,4:-4,4:-4]|o[:,:,k:]; o[:,:,k:]=np.stack([nd.binary_fill_holes(a) for a in o[:,:,k:]])      # no mouth, no eye sockets
    f=dist(np.where(o,-1.,1.)); log('body',time.time()-t0)
    z=Z[None,None,:]; x=np.abs(X)[:,None,None]; y=Y[None,:,None]; mix=lambda p,q,w:p*(1-w)+q*w; el,hx,zc,zn=J['elbow'],J['wrist'],J['hip'][2],141.
    def on(fn,f,a,b,m=8.,x0=None):      # only where it is used
        i,j=[int(np.clip(round((v-lo[2])/H),0,f.shape[2])) for v in(a-m,b+m)]; k=0 if x0 is None else int((x0-lo[0])/H); o=f.copy(); o[k:,:,i:j]=fn(f[k:,:,i:j]); return o
    from multiprocessing import get_context
    global JOBS; JOBS=dict(hip=lambda:on(lambda a:close(a,5.),f,zc-16,zc+18),head=lambda:on(lambda a:close(openn(a,HEAD[0]),HEAD[1]),f,zn-3,200),chest=lambda:on(lambda a:close(openn(a,CH[0]),CH[1]),f,100,137,15.),arm=lambda:on(lambda a:close(a,.8),f,hx[2]-1,126,3.,8.),foot=lambda:on(lambda a:close(a,3.),f,-20,9,4.))
    with get_context('fork').Pool(4) as p: D=dict(zip(JOBS,p.map(_job,list(JOBS),1)))
    g=mix(f,D['hip'],R(z,zc-16,zc-9)*(1-R(z,zc+10,zc+18))*(1-R(x,11,15)))
    hd=D['head']; g=mix(g,hd,R(z,zn-3,zn+1))
    q=D['chest']; g=mix(g,q,R(z,100,110)*(1-R(z,130,137))*np.maximum(1-R(x,12.5,16.5),R(z,120,125))*(1-R(y,-2.5,2)))
    arm=R(x-(el[0]-6.2)-(el[2]-z)*np.tan(np.radians(AO-2.5)),-1,1.5)*(1-R(z,118,126)); g=mix(g,D['arm']-.12,arm*(1-R(z,hx[2]-1,hx[2]+4))); g=mix(g,D['foot']-.3,1-R(z,5,9))
    g=dist(g-(LEG(Z)[None,None,:]*(1-arm)+ARM(Z)[None,None,:]*arm).astype(np.float32)); log('calmed',time.time()-t0)
    s=mix(G(g,2.),G(g,1.7),R(z,zn-4,zn+3)); s=mix(s,G(g,CH[2]),R(z,104,116)*(1-R(z,128,136))*(1-R(x,13.5,17.5))*(1-R(y,-2,3)))
    s=mix(s,G(g,1.6),arm); s=mix(s,G(g,.65),arm*(1-R(z,hx[2]-8,hx[2]+5))); s=mix(s,G(g,1.2),1-R(z,8,16))
    wc=R(z,102,112)*(1-R(z,130,138))*(1-R(x,13.5,17.5))*(1-R(y,-2,3)); s=G(mix(keep(g,s),keep(g,s,8.),wc),.6); s=s-HIPW*R(z,46,86)*(1-R(z,91,110))*R(x,7,12)*(1-arm)
    q=on(lambda a:G(close(a,12.),2.6),s,119,137,13.); s=mix(s,q,R(z,119,125)*(1-R(z,132,137))*R(x,8,12)*R(-y,-2.5,2.)); log('smooth',time.time()-t0)
    return s.astype(np.float32),lo,J,f
def iso(s,lo,cut=None):
    from skimage.measure import marching_cubes
    X=lo[0]+H*np.arange(s.shape[0]); i=int(round(-X[0]/H)); r=s[i:]; g=np.concatenate([r[:0:-1],r],0)
    if cut is not None: g=np.maximum(g,(lo[1]+H*np.arange(s.shape[1])-cut)[None,:,None])
    v,t,_,_=marching_cubes(np.pad(g,1,constant_values=5.),0); v=(v-1)*H+[-(len(r)-1)*H,lo[1],lo[2]]; return v,t[:,::-1]
if __name__=='__main__':
    s,lo,J,f=make(); np.savez(W+'skin.npz',s=s,lo=lo,**{'J_'+k:v for k,v in J.items()}); print({k:v.round(1).tolist() for k,v in J.items()},s.shape)
    import trimesh; v,t=iso(s,lo); m=trimesh.Trimesh(v,t); m.fix_normals(); print(m.bounds.round(1).tolist(),m.volume); m.export(W+'skin.stl')

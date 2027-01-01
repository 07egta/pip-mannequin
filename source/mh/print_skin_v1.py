import sys, math, json, time
sys.path.insert(0,'/home/claude/skin'); sys.path.insert(1,'/home/claude/mh'); sys.path.insert(2,'/home/claude/cad-9f56/gen5')
import importlib.util
def load(n,p):
    s=importlib.util.spec_from_file_location(n,p); m=importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
import base as SB                      # shape: coordinator's body mix
mine=load('mybody','/home/claude/mh/body.py')
import numpy as np
from scipy.interpolate import PchipInterpolator as PI
from scipy.sparse import coo_matrix
B=5.0
SHAPE=json.load(open('/home/claude/mh/shape.json'))
EXTRA={k:SHAPE.pop(k,1.0) for k in('shoulder','neck','waist','hip')}
def ss(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*t*(t*(6*t-15)+10)
from scipy.interpolate import CubicSpline
from scipy import ndimage as nd
def smooth1(k,v,s=4.0):   # C-infinity-like profile: pchip, then a wide blur
    t=np.arange(-30,200,.5); y=PI(k,v)(np.clip(t,k[0],k[-1])); y=nd.gaussian_filter1d(y,s/.5); return CubicSpline(t,y)
def printed(arm=8.):
    Vr,F,j=SB.build(**SHAPE)
    mine.human=lambda *a,**k:(np.array(Vr),None,None)
    mine.tri_F=F
    _,F0,G0=mine.base(); mine.human=lambda *a,**k:(np.array(Vr),F0,G0)
    Q,T,J,qd,_=mine.posed(arm=arm); n=len(Q); wA=np.zeros(n)
    for b,l in mine.W_.items():
        if b[:-2] in('upperarm01','upperarm02','lowerarm01','lowerarm02','wrist') or b.startswith(('finger','metacarpal')):
            for i,w in l: wA[i]+=w
    e=np.concatenate([qd[:,[0,1]],qd[:,[1,2]],qd[:,[2,3]],qd[:,[3,0]]]); e=e[e[:,0]!=e[:,1]]
    A=coo_matrix((np.ones(2*len(e)),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),shape=(n,n)).tocsr(); A.data[:]=1; deg=np.maximum(np.asarray(A.sum(1)).ravel(),1)
    for _ in range(14): wA=.5*wA+.5*(A@wA)/deg
    return Q,T,J,F,wA

sk=load('coskin','/home/claude/skin/skin.py'); from skimage.measure import marching_cubes
H=.3; sk.H=H
def G(f,s): return nd.gaussian_filter(f,s/H,truncate=3.5)
S_=smooth1([-5,4,10,16,28,40,46,52,58,70,76,82,88,94,100,106,112,118,124,130,136,142,148,160],[.9,.9,1.4,1.1,-.6,-.8,-.1,1.5,1.6,1.0,.8,-.5,-2.0,-1.6,1.4,2.0,1.3,.3,-.7,-.6,1.0,3.0,2.3,2.0])
A_=smooth1([50,64,70,76,82,88,94,100,106,112,118,124,130,140],[3.2,3.2,2.0,3.0,4.6,5.1,5.0,4.8,4.7,3.8,3.0,2.4,1.6,.6])
K_=smooth1([0,70,76,82,88,94,100,106,160],[1,1,.985,.92,.835,.85,.965,1,1],3.)
LEG=smooth1([-5,4,9,15,30,40,47,55,68,82,160],[.2,.25,1.0,.8,.45,.7,1.0,.6,.2,0,0],2.)
ARM=smooth1([50,66,76,82,90,98,105,112,122,132,160],[.25,.25,.35,.6,.6,.8,1.05,.8,.35,.1,.1],2.)
def make(verbose=True,dbg=None):
    Q,T,J,F,wA=printed(); z=Q[:,2].copy(); yb=B+1.2
    ft=1-ss(4,13,z)
    Q[:,1]=np.where(Q[:,1]<3,3+(Q[:,1]-3)*(1+.20*ft),Q[:,1]); cx=9.1+.10*np.maximum(0,-Q[:,1]); xa=np.abs(Q[:,0])
    Q[:,0]=np.sign(Q[:,0])*(xa+(xa-cx)*.32*ft*(xa>1))
    Q[:,1]+=(1-wA)*S_(z)+wA*A_(z); k=K_(z)*(1-wA)+wA; Q[:,1]=yb+(Q[:,1]-yb)*k
    def sh(p,arm): 
        y=p[1]+(A_ if arm else S_)(p[2]); return np.array([p[0],y if arm else yb+(y-yb)*K_(p[2]),p[2]])
    J={a:sh(v,a in('shoulder','elbow','wrist','knuckle')) for a,v in J.items()}
    m=sk.mesh(Q,F); f,lo=sk.sdf(m,h=H,pad=14)
    if dbg is not None: dbg['f']=f;dbg['lo']=lo;dbg['m']=m
    X,Y,Z=[lo[i]+H*np.arange(f.shape[i]) for i in range(3)]; z=Z[None,None,:]; x=np.abs(X)[:,None,None]; y=Y[None,:,None]
    mix=lambda p,q,w:p*(1-w)+q*w; R=sk.ramp; el=J['elbow']; hx=J['wrist']; zc=J['hip'][2]; zn=141.0
    g=mix(f,sk.close(f,5.0),R(z,zc-16,zc-9)*(1-R(z,zc+10,zc+18))*(1-R(x,11,15)))
    g=mix(g,sk.close(sk.openn(f,2.6),9.0),R(z,zn-3,zn+1))
    arm=R(x-(el[0]-6.2)-(el[2]-z)*np.tan(np.radians(5.5)),-1,1.5)*(1-R(z,118,126))
    g=mix(g,sk.close(f,.8)-.12,arm*(1-R(z,hx[2]-1,hx[2]+4)))
    g=mix(g,sk.close(f,3.0)-.3,1-R(z,5,9))
    g=g-(LEG(Z)[None,None,:]*(1-arm)+ARM(Z)[None,None,:]*arm).astype(np.float32); g=sk.dist(g)
    if dbg is not None: dbg['g']=g
    a=G(g,2.0); s=mix(a,G(g,1.7),R(z,zn-4,zn+3))
    s=mix(s,G(g,3.6),R(z,104,116)*(1-R(z,128,136))*(1-R(x,12,17))*(1-R(y,-3,2)))
    s=mix(s,G(g,1.6),arm); s=mix(s,G(g,.65),arm*(1-R(z,hx[2]-8,hx[2]+5))); s=mix(s,G(g,1.2),1-R(z,8,16))
    s=G(sk.keep(g,s),.6)
    if dbg is not None: dbg['s0']=s.copy()
    # flat sole, straight sides just above the floor
    z0=.4; k0=int(round((z0+2.2-lo[2])/H))
    for q in range(k0-1,-1,-1): s[:,:,q]=np.minimum(s[:,:,q],s[:,:,q+1]+.40*H)
    # nothing hangs over the bed: every layer rests on the one below (about 55 deg), at the back only
    u=s.copy(); al=.72
    for q in range(1,u.shape[1]): u[:,q]=np.minimum(u[:,q],u[:,q-1]+al*H)
    u=G(u,.45)
    w=R(y,B-9,B-5); s=s*(1-w)+u*w
    return s.astype(np.float32),lo,J
def iso(s,lo,cut=True):
    X,Y,Z=[lo[i]+H*np.arange(s.shape[i]) for i in range(3)]; g=s
    if cut: g=np.maximum(np.maximum(s,(Y-B)[None,:,None]),(.4-Z)[None,None,:])
    v,t,_,_=marching_cubes(g,0); return v*H+lo,t[:,::-1]
if __name__=='__main__':
    t0=time.time(); s,lo,J=make(); print('time',time.time()-t0)
    np.savez('/home/claude/mh/pskin.npz',s=s,lo=lo,**{'J_'+k:v for k,v in J.items()}); print({k:v.round(1).tolist() for k,v in J.items()})
    from tools import render
    v,t=iso(s,lo); n=mine.norms(v,t); b={'b':dict(p=v,i=t,n=n)}; vol=np.einsum('ij,ij->i',v[t[:,0]],np.cross(v[t[:,1]],v[t[:,2]])).sum()/6; print(len(t),v.min(0).round(2),v.max(0).round(2),'cm3',vol/1000)
    render(b,None,[(0,2,(0,-4,80),172),(40,6,(0,-4,80),172),(90,2,(0,-4,80),172),(180,2,(0,-4,80),172)],W=400,H=900,out='pskin.png')
    render(b,None,[(25,4,(0,-5,146),36),(90,2,(0,-5,146),36),(-75,4,(24,0,72),40),(30,12,(8,-8,10),40)],W=400,H=440,out='pskin2.png')

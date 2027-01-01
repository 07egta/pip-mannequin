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
AO=10.
def printed(arm=AO):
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
S_=smooth1([-5,4,10,16,28,40,46,52,58,70,76,82,88,94,100,106,112,118,124,130,136,142,148,160],[.9,.9,1.4,1.1,-.6,-.8,-.1,1.5,1.6,1.0,.8,-.5,-2.0,-1.6,1.4,2.0,1.3,.3,-.7,-.5,1.0,2.0,2.1,2.1])
A_=smooth1([50,64,70,76,82,88,94,100,106,112,118,124,130,140],[3.2,3.2,2.0,3.0,4.6,5.1,5.0,4.8,4.7,3.8,3.1,2.9,2.4,1.2])
K_=smooth1([0,70,76,82,88,94,100,106,160],[1,1,.975,.89,.80,.825,.955,1,1],3.)
LEG=smooth1([-5,4,9,15,30,40,47,55,68,82,160],[.9,1.1,1.65,1.55,1.3,1.25,1.75,1.1,.25,.1,0],2.5)
ARM=smooth1([50,66,76,82,90,98,105,112,122,132,160],[.25,.25,.4,.7,.95,1.4,1.65,1.1,.35,.1,.1],2.)
HEAD=(2.6,5.0); CH=(5.0,14.0,4.4); HIPW=1.35
def hand(s,X,Y,Z,J,L=17.6):
    """a calm hand: joined fingers as one leaf, thumb close to it, a faint line between the fingers"""
    w=J['wrist']; a=math.radians(AO); o=s.copy()
    for sd in(1,-1):
        i=np.where((sd*X>12)&(sd*X<32))[0]; k=np.where((Z>w[2]-L-6)&(Z<w[2]+6))[0]; j=np.where((B-Y>-3)&(B-Y<14))[0]
        x,h,z=np.meshgrid(sd*X[i],B-Y[j],Z[k],indexing='ij')
        t=((x-w[0])*math.sin(a)-(z-w[2])*math.cos(a)); v=(x-w[0])*math.cos(a)+(z-w[2])*math.sin(a)   # along the arm, across the palm (+ = back of the hand)
        T=np.clip(t/L,-.3,1.0)
        pr=lambda kk,vv:PI(kk,vv)(T)
        K=[-.3,0,.16,.34,.5,.68,.84,.94,1.0]
        wx=pr(K,[2.4,2.2,2.05,1.95,1.75,1.5,1.22,.95,.5]); wh=pr(K,[2.95,2.75,2.95,3.35,3.4,3.15,2.6,2.0,.9])
        ch=pr(K,[2.5,2.45,2.75,3.3,3.4,3.25,3.05,2.95,2.9]); cv=pr(K,[0,0,.05,0,-.15,-.5,-.95,-1.25,-1.45])
        r=np.sqrt(((v-cv)/wx)**2+((h-ch)/wh)**2); q=(r-1)*np.minimum(wx,wh)*.9; q=np.maximum(q,np.where(t>L-.3,t-L+.0,-9))
        for c in(-1.45,0.05,1.5):   # faint finger lines, back of the hand only
            q=q+.38*np.exp(-((h-ch-c*wh/3.3)/.42)**2)*sk.ramp(T,.46,.62)*(v>cv)
        A,Bb=(-.03,.10),(.52,-.55)   # thumb: (t, v) start and end, h from 5.4 to 6.9
        p0=np.array([.4,-.2,3.8]); p1=np.array([5.0,-.9,6.1]); p2=np.array([11.0,-1.0,6.5])
        def seg(a_,b_,r0,r1):
            d=b_-a_; u=np.clip(((t-a_[0])*d[0]+(v-a_[1])*d[1]+(h-a_[2])*d[2])/(d@d),0,1); return np.sqrt((t-a_[0]-u*d[0])**2+(v-a_[1]-u*d[1])**2+(h-a_[2]-u*d[2])**2)-(r0+(r1-r0)*u)
        th=np.minimum(seg(p0,p1,1.7,1.45),seg(p1,p2,1.45,.7)); kk=1.2
        e=np.clip(.5+.5*(q-th)/kk,0,1); q=q*(1-e)+th*e-kk*e*(1-e)
        b=sk.ramp(t,-1.5,2.0); sub=o[np.ix_(i,j,k)]; reach=sk.ramp(x,13.5,15.0) if 0 else 1.0
        far=(v<-5.5)   # thigh side stays as it is
        o[np.ix_(i,j,k)]=np.where(far,sub,np.where(v<-3.6,np.minimum(np.maximum(sub,-(v+3.6)*0+sub),9),sub*(1-b)+q*b)) if False else np.where((v<-4.2),sub,sub*(1-b)+q*b)
    return o.astype(np.float32)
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
    k0=int((132-lo[2])/H); o=nd.binary_closing(np.pad(sk.close(f[:,:,k0:],1.5)<=0,1),iterations=1)[1:-1,1:-1,1:-1]
    for i in range(o.shape[0]): o[i]=nd.binary_fill_holes(o[i])
    hd=f.copy(); hd[:,:,k0:]=np.where(o,-1,1); hd=sk.close(sk.openn(sk.dist(hd),HEAD[0]),HEAD[1]); g=mix(g,hd,R(z,zn-3,zn+1))
    # chest: one calm surface
    q=sk.close(sk.openn(f,CH[0]),CH[1]); g=mix(g,q,R(z,100,110)*(1-R(z,130,137))*np.maximum(1-R(x,12.5,16.5),R(z,120,125))*(1-R(y,-2.5,2)))
    arm=R(x-(el[0]-6.2)-(el[2]-z)*np.tan(np.radians(AO-2.5)),-1,1.5)*(1-R(z,118,126))
    g=mix(g,sk.close(f,.8)-.12,arm*(1-R(z,hx[2]-1,hx[2]+4)))
    g=mix(g,sk.close(f,3.0)-.3,1-R(z,5,9))
    g=g-(LEG(Z)[None,None,:]*(1-arm)+ARM(Z)[None,None,:]*arm).astype(np.float32); g=sk.dist(g)
    if dbg is not None: dbg['g']=g
    a=G(g,2.0); s=mix(a,G(g,1.7),R(z,zn-4,zn+3))
    s=mix(s,G(g,CH[2]),R(z,104,116)*(1-R(z,128,136))*(1-R(x,13.5,17.5))*(1-R(y,-2,3)))
    s=mix(s,G(g,1.6),arm); s=mix(s,G(g,.65),arm*(1-R(z,hx[2]-8,hx[2]+5))); s=mix(s,G(g,1.2),1-R(z,8,16))
    wc=(R(z,102,112)*(1-R(z,130,138))*(1-R(x,13.5,17.5))*(1-R(y,-2,3))).astype(np.float32); s=G(mix(sk.keep(g,s),sk.keep(g,s,8.),wc),.6)
    s=s-(HIPW*R(z,46,86)*(1-R(z,91,110))*R(x,7,12)*(1-arm)).astype(np.float32)
    # front of the shoulder: the crease between chest and arm becomes one calm swell, with room for the joint
    q=sk.close(sk.dist(s),12.); q=G(q,2.6); w=R(z,119,125)*(1-R(z,132,137))*R(x,8,12)*R(-y,-2.5,2.); s=mix(s,q,w.astype(np.float32))
    # room for the joints inside: each hidden ball gets a soft swell where the body would be too thin
    JC=json.load(open('/home/claude/mh/joints_cfg.json')); hh=B-y
    def swell(s,p0,p1,r0,r1,kk):
        p0,p1=np.array(p0,float),np.array(p1,float); d=p1-p0; t=np.clip(((x-p0[0])*d[0]+(hh-p0[1])*d[1]+(z-p0[2])*d[2])/max(d@d,1e-9),0,1)
        q=(np.sqrt((x-p0[0]-t*d[0])**2+(hh-p0[1]-t*d[1])**2+(z-p0[2]-t*d[2])**2)-(r0+(r1-r0)*t)).astype(np.float32); e=np.clip(.5+.5*(s-q)/kk,0,1); return s*(1-e)+q*e-kk*e*(1-e)
    c=JC['shoulder']['c']; s=swell(s,(c[0]+.6,c[1]+.1,c[2]-.8),(c[0]+2.9,3.9,c[2]-13),4.75,2.9,2.6)
    c=JC['hip']['c']; s=swell(s,c,c,JC['hip']['r']+1.35,JC['hip']['r']+1.35,2.5)
    c=JC['neck']['c']; s=swell(s,(0,5.0,c[2]+.5),(0,4.4,c[2]-8.5),5.1,4.5,2.0)
    q=G(sk.close(sk.dist(s),7.),3.); w=R(z,72,79)*(1-R(z,92,100))*(1-R(x,5,9))*R(-y,-1,3); s=mix(s,q,w.astype(np.float32))
    s=G(hand(s,X,Y,Z,J),.35)
    if dbg is not None: dbg['s0']=s.copy()
    # flat sole, straight sides just above the floor
    z0=.4; k0=int(round((z0+2.2-lo[2])/H))
    for q in range(k0-1,-1,-1): s[:,:,q]=np.minimum(s[:,:,q],s[:,:,q+1]+.40*H)
    # nothing hangs over the bed: every layer rests on the one below (about 50 deg), at the back only
    q0=int(round((B-9-lo[1])/H)); q1=min(s.shape[1]-1,int(round((B+.6-lo[1])/H))); u=s.copy()
    CM=(np.abs(X)[:,None]<3.4)|((Z[None,:]>114)&(np.abs(X)[:,None]>8))
    AL=((1.10-.30*(1-ss(46,84,Z)))[None,:]-.70*(ss(14,16,np.abs(X))[:,None]*(ss(74,86,Z)*(1-ss(108,122,Z)))[None,:]))*H      # sideways growth per layer: about 48 deg on the body, 34 deg on the legs (thicker walls beside the hinges)
    def sd2(f):     # signed distance in the layer, finer than the grid
        m=f<=0; d=(nd.distance_transform_edt(~m)-nd.distance_transform_edt(m)); d=np.where(d>0,d-.5,d+.5)*H
        gx,gz=np.gradient(f,H); g=np.maximum(np.hypot(gx,gz),.15); n=f/g; return np.where(np.abs(d)<.6*H,np.clip(n,-1.2*H,1.2*H),d)
    pr=sd2(u[:,q0])
    for q in range(q0+1,q1+1):
        u[:,q]=np.minimum(u[:,q],pr+AL); m=u[:,q]<=0; mm=nd.distance_transform_edt(nd.distance_transform_edt(~m)*H<=1.9)*H>1.9; mm&=CM; u[:,q]=np.where(mm&~m,np.minimum(u[:,q],-.12),u[:,q])
        pr=sd2(u[:,q])
    u[:,q1+1:]=u[:,q1:q1+1]; u=G(u,.45); w=R(y,B-9,B-6); s=s*(1-w)+u*w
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

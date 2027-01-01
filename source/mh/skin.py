from body import *
import ctypes, time
from scipy import ndimage as nd
from scipy.interpolate import PchipInterpolator as PI, CubicSpline
from skimage import measure
C2=ctypes.CDLL('/home/claude/mh/r2.so')
B=5.0; H=.25
def smoothstep(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*t*(t*(6*t-15)+10)
CFG=dict(gender=.7,muscle=.42,weight=.30,arm=8.)
def build(cfg=CFG,verbose=False):
    Q,T,J,qd,_=posed(**cfg)
    # arm weight by geometry (smooth across the shoulder)
    from scipy.sparse import coo_matrix
    n=len(Q); wA=np.zeros(n)
    for b,l in W_.items():
        if b[:-2] in('upperarm01','upperarm02','lowerarm01','lowerarm02','wrist') or b.startswith(('finger','metacarpal')):
            for i,w in l: wA[i]+=w
    e=np.concatenate([qd[:,[0,1]],qd[:,[1,2]],qd[:,[2,3]],qd[:,[3,0]]]); e=e[e[:,0]!=e[:,1]]
    A=coo_matrix((np.ones(2*len(e)),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),shape=(n,n)).tocsr(); A.data[:]=1; deg=np.maximum(np.asarray(A.sum(1)).ravel(),1)
    for _ in range(12): wA=.5*wA+.5*(A@wA)/deg
    z=Q[:,2]
    s=PI([-5,4,10,22,34,46,54,66,76,86,94,101,112,121,130,137,143,150,170],[.6,.6,1.0,.4,-1.4,-.4,1.1,.8,.2,-2.6,.2,1.6,.4,-1.0,-.4,1.6,2.2,1.4,1.4])
    a=PI([50,62,70,76,82,90,100,110,120,127,134,140],[2.2,2.4,2.4,3.6,4.8,5.0,4.7,3.7,2.6,1.6,.6,.2])
    Q=Q.copy(); Q[:,1]+=(1-wA)*s(z)+wA*a(z)
    # flatter belly and pelvis, seen from the side
    k=PI([50,66,78,88,97,108,120],[1,.97,.90,.87,.92,.985,1.])(np.clip(z,50,120)); yb=B+1.2; Q[:,1]=np.where((Q[:,1]<yb)&(z>50)&(z<120),yb+(Q[:,1]-yb)*(k*(1-wA)+wA),Q[:,1])
    sh=lambda p,arm:np.array([p[0],p[1]+(a if arm else s)(p[2]),p[2]])
    J={k:sh(v,k in('shoulder','elbow','wrist','knuckle')) for k,v in J.items()}
    # Catmull-Clark x1 by trimesh loop is enough before voxelising
    V2,T2=trimesh_loop(Q,T)
    o=np.array([0,-24.,-3.]); N=np.array([int(33/H)+1,int(38/H)+1,int(167/H)+1],np.int32)
    vote=np.zeros(N,np.int8); tr=V2[T2].astype(np.float32).reshape(-1,9)
    tr=np.ascontiguousarray(tr); 
    for ax in range(3):
        C2.occ(len(tr),tr.ctypes.data_as(ctypes.c_void_p),N.ctypes.data_as(ctypes.c_void_p),o.astype(np.float32).ctypes.data_as(ctypes.c_void_p),ctypes.c_float(H),ax,vote.ctypes.data_as(ctypes.c_void_p))
    occ=vote>=2
    occ=nd.binary_closing(np.pad(occ,6,mode='edge'),iterations=3)[6:-6,6:-6,6:-6]|occ
    lab,_=nd.label(~occ); bg=lab[-1,0,0]; occ=lab!=bg   # fill hollows
    full=np.concatenate([occ[:0:-1],occ],0)
    d=(nd.distance_transform_edt(~full)-nd.distance_transform_edt(full))*H
    d=d[N[0]-1:].astype(np.float32)
    return Q,T,J,d,o,N,wA
def trimesh_loop(V,T,it=2):
    import trimesh
    u=np.unique(T); m=-np.ones(len(V),int); m[u]=np.arange(len(u)); v,f=V[u],m[T]
    for _ in range(it): v,f=trimesh.remesh.subdivide_loop(v,f,iterations=1)
    return v,f
def smooth(d,o,N,J):
    X,Y,Z=[o[i]+H*np.arange(N[i]) for i in range(3)]
    x=X[:,None,None];y=Y[None,:,None];z=Z[None,None,:]
    G={0:d}
    for sg in(.6,1.2,2.0,3.0): G[sg]=nd.gaussian_filter(d,sg/H,mode=['mirror','nearest','nearest'],truncate=3)
    lv=[0,.6,1.2,2.0,3.0]
    # wanted smoothing (mm) by place
    armx=16.2+np.clip((118-z)*.10,0,5.5)
    isarm=smoothstep(-1.2,1.2,x-armx)*(1-smoothstep(118,128,z))
    sg=np.full((1,1,len(Z)),1.0)*PI([-3,3,8,18,48,60,78,90,104,120,132,140,146,152,163],[.9,.9,1.1,1.5,1.4,1.8,2.6,2.6,2.2,2.6,2.0,1.4,1.1,1.2,1.5])(z)
    face=smoothstep(140,146,z); ear=face*smoothstep(4.6,6.4,x)*smoothstep(-8,-5,y)
    sg=sg+ear*1.6
    sga=PI([50,68,74,80,92,102,118,130],[.6,.65,.9,1.2,1.4,1.4,2.0,2.4])(z)
    sg=sg*(1-isarm)+sga*isarm
    sg=np.clip(sg,0,2.99)
    out=np.zeros_like(d); sg=np.broadcast_to(sg,d.shape)
    for a,b in zip(lv[:-1],lv[1:]):
        m=(sg>=a)&(sg<=b) if a==0 else (sg>a)&(sg<=b); t=((sg-a)/(b-a))[m]; out[m]=(1-t)*G[a][m]+t*G[b][m]
    # thicken slim places a little
    th=PI([-3,4,9,15,24,40,47,56,80,160,170],[.2,.3,1.1,1.0,.5,.25,.3,.2,.2,.2,.2])(z)*np.ones_like(x)
    nk=np.exp(-((z-140)/5.)**2)*(np.abs(x)<9)*.5
    tha=PI([50,60,72,79,86,94,102,112,130],[.45,.45,.5,.8,.6,.4,.5,.35,.3])(z)
    out-= (th+nk)*(1-isarm)+tha*isarm
    # second light pass so that everything stays curvature-continuous
    hand=isarm*(z<78)
    f=nd.gaussian_filter(out,.7/H,mode=['mirror','nearest','nearest'],truncate=3); f2=nd.gaussian_filter(out,.35/H,mode=['mirror','nearest','nearest'],truncate=3)
    return (f*(1-hand)+f2*hand).astype(np.float32),X,Y,Z
def underfill(f,Y,al=.72):
    f=f.copy(); kb=int(round((B-Y[0])/H))
    for k in range(1,f.shape[1]):
        if Y[k]>B+1: break
        f[:,k]=np.minimum(f[:,k],f[:,k-1]+al*H)
    return f
def mesh(f,X,Y,Z,cut=True):
    g=np.concatenate([f[:0:-1],f],0)
    if cut: g=np.maximum(g,(Y-B)[None,:,None])
    v,t,_,_=measure.marching_cubes(np.pad(g,1,constant_values=5.),0); v=(v-1)*H+[-X[-1],Y[0],Z[0]]
    return v,t[:,::-1]
if __name__=='__main__':
    t0=time.time(); Q,T,J,d,o,N,wA=build(); print('sdf',time.time()-t0); f,X,Y,Z=smooth(d,o,N,J); g=underfill(f,Y); print('smooth',time.time()-t0)
    np.savez('/home/claude/mh/skin.npz',f=f,g=g,X=X,Y=Y,Z=Z,**{'J_'+k:v for k,v in J.items()})
    print({k:v.round(1).tolist() for k,v in J.items()})
    from tools import render
    v,t=mesh(g,X,Y,Z); print(len(t),v.min(0),v.max(0)); n=norms(v,t)
    vol=np.einsum('ij,ij->i',v[t[:,0]],np.cross(v[t[:,1]],v[t[:,2]])).sum()/6; print('vol cm3',vol/1000)
    render({'b':dict(p=v,i=t,n=n)},None,[(0,2,(0,-7,80),172),(40,6,(0,-7,80),172),(90,2,(0,-7,80),172),(180,2,(0,-7,80),172)],W=400,H=900,out='skin.png')
    render({'b':dict(p=v,i=t,n=n)},None,[(25,4,(0,-7,146),36),(90,2,(0,-7,146),36),(60,6,(22,-2,72),40),(30,12,(8,-8,8),40)],W=400,H=440,out='skin2.png')

import json,base64,numpy as np,ctypes,math,sys
import trimesh, manifold3d as m3
C=ctypes.CDLL('/home/claude/cad-9f56/gen6/r.so')
def load(f):
    d=json.load(open(f)); B={}
    for b in d['bodies']:
        s=d['shapes'][b['shape']]
        p=np.frombuffer(base64.b64decode(s['positions']),np.float32).reshape(-1,3).astype(float)
        i=np.frombuffer(base64.b64decode(s['indices']),np.uint32).reshape(-1,3)
        n=np.frombuffer(base64.b64decode(s['normals']),np.float32).reshape(-1,3)
        M=np.array(b['matrix'],float).reshape(4,4)
        if abs(M[3,:3]).sum()>1e-9: M=M.T
        p=p@M[:3,:3].T+M[:3,3]; n=n@M[:3,:3].T
        if np.linalg.det(M[:3,:3])<0: i=i[:,::-1]
        B[b['id'].split('#')[1]]=dict(p=p,i=i,n=n,vol=s['volume'])
    for s_ in 'rl':
        h=B.pop('hand_'+s_,None)
        if h:
            a=B['forearm_'+s_]; a['i']=np.concatenate([a['i'],h['i']+len(a['p'])]); a['p']=np.concatenate([a['p'],h['p']]); a['n']=np.concatenate([a['n'],h['n']]); a['vol']+=h['vol']
    J={j['name']:(np.array(j['axis'][0],float),np.array(j['axis'][1],float),j['limits']) for j in d['joints'] if j.get('axis')}
    X=np.eye(3)
    for n,a,b in (('waist','waist_bend','waist_side'),('neck','neck_nod','neck_side')):
        if a in J:
            o=J[a][0]
            for k,ax in zip('xyz',X): J[f'{n}#{k}']=(o,ax,[-15,15])
    return B,J
SID={'r':'right','l':'left'}
def rot(ax,o,a):
    ax=ax/np.linalg.norm(ax); K=np.array([[0,-ax[2],ax[1]],[ax[2],0,-ax[0]],[-ax[1],ax[0],0]])
    R=np.eye(3)+math.sin(a)*K+(1-math.cos(a))*K@K; M=np.eye(4); M[:3,:3]=R; M[:3,3]=o-R@o; return M
def pose(B,J,ang,root='torso',J0=None):
    '''ang: joint name -> deg change from the built pose. axes as built. returns body->4x4'''
    def r(nm):
        if nm not in ang or not ang[nm]: return np.eye(4)
        o,a,_=J[nm]; return rot(a,o,math.radians(ang[nm]))
    T={'torso':np.eye(4)}
    T['head']=r('neck#z')@r('neck#x')@r('neck#y')
    T['pelvis']=r('waist#z')@r('waist#x')@r('waist#y')
    for s in 'rl':
        S=SID[s]
        T['upper_arm_'+s]=r(S+'_shoulder_swing')@r(S+'_shoulder_out'); T['forearm_'+s]=T['upper_arm_'+s]@r(S+'_elbow')
        T['thigh_'+s]=T['pelvis']@r(S+'_hip_swing')@r(S+'_hip_out'); T['shin_'+s]=T['thigh_'+s]@r(S+'_knee'); T['foot_'+s]=T['shin_'+s]@r(S+'_ankle')
    if root!='torso':
        I=np.linalg.inv(T[root]); T={k:I@v for k,v in T.items()}
    return T
def ap(M,p): return p@M[:3,:3].T+M[:3,3]
def man(b,M=None):
    p=b['p'] if M is None else ap(M,b['p'])
    # weld
    q,inv=np.unique(np.round(b['p'],5),axis=0,return_inverse=True); 
    P=np.zeros_like(q); P[inv]=p
    f=inv[b['i']]; f=f[(f[:,0]!=f[:,1])&(f[:,1]!=f[:,2])&(f[:,0]!=f[:,2])]
    return m3.Manifold(m3.Mesh(P.astype(np.float32),f.astype(np.uint32)))
def render(B,T,views,W=700,H=1000,out='/tmp/x.png',center=None,mm=None,ss=2,cols=None,title=None,hide=(),zebra=False):
    from PIL import Image
    ims=[]
    for (az,el,*rest) in views:
        cen=np.array(rest[0] if rest else (center or (0,-8,80)),float); span=rest[1] if len(rest)>1 else (mm or 175)
        a,e=math.radians(az),math.radians(el)
        f=np.array([math.sin(a)*math.cos(e),math.cos(a)*math.cos(e),-math.sin(e)]) # view dir; az0 = looking +Y (front)
        r=np.array([math.cos(a),-math.sin(a),0]); u=np.cross(r,f)
        w,h=W*ss,H*ss; s=h/span
        V=[];Nn=[];Id=[]
        for k,(nm,b) in enumerate(B.items()):
            if nm in hide: continue
            M=T[nm] if T else np.eye(4); p=ap(M,b['p'])-cen; n=b['n']@M[:3,:3].T
            q=np.stack([w/2+s*(p@r),h/2-s*(p@u),p@f],1)
            V.append(q[b['i']].reshape(-1,9)); Nn.append(n[b['i']].reshape(-1,9)); Id.append(np.full(len(b['i']),k))
        V=np.concatenate(V).astype(np.float32);Nn=np.concatenate(Nn).astype(np.float32);Id=np.concatenate(Id).astype(np.int32)
        z=np.full(w*h,1e9,np.float32);N=np.zeros(3*w*h,np.float32);I=np.full(w*h,-1,np.int32)
        P=lambda x:x.ctypes.data_as(ctypes.c_void_p)
        C.raster(len(V),P(np.ascontiguousarray(V)),P(np.ascontiguousarray(Nn)),P(Id),w,h,P(z),P(N),P(I))
        ao=np.zeros(w*h,np.float32); C.ssao(w,h,P(z),P(ao),ctypes.c_float(3.0),ctypes.c_float(s))
        ao2=np.zeros(w*h,np.float32); C.ssao(w,h,P(z),P(ao2),ctypes.c_float(.8),ctypes.c_float(s))
        N=N.reshape(-1,3); N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-9
        fl=(N@f)>0; N[fl]*=-1
        key=(-.55*r+.75*u-.6*f); key/=np.linalg.norm(key); rim=(.9*r+.2*u+.2*f); rim/=np.linalg.norm(rim)
        d=np.clip(N@key,0,1); hem=.5+.5*(N@u); rm=np.clip(N@rim,0,1)
        sh=(.18+.30*hem)*ao*ao2+.62*d*(.45+.55*ao)*ao2+.10*rm
        hv=key-f; hv/=np.linalg.norm(hv); sp=np.clip(N@hv,0,1)**40*.10
        base=np.array([232,224,210])/255.
        im=np.ones((w*h,3))*np.array([.955,.955,.96]); m=I>=0
        cc=base if cols is None else np.array([cols.get(nm,base) for nm in B])[I[m]]
        im[m]=np.clip(cc*sh[m,None]*1.12+sp[m,None],0,1)
        if zebra:
            rf=f-2*(N@f)[:,None]*N; q=np.arctan2(rf@r,np.hypot(rf@u,rf@f)+1e-9); im[m]=(np.where(np.sin(q*16)>0,.93,.12)*(.55+.45*np.minimum(ao,ao2)))[m,None]
        im=(im.reshape(h,w,3)*255).astype(np.uint8)
        ims.append(Image.fromarray(im).resize((W,H),Image.LANCZOS))
    from PIL import Image as Im
    o=Im.new('RGB',(W*len(ims),H))
    for i,x in enumerate(ims): o.paste(x,(i*W,0))
    o.save(out); return o

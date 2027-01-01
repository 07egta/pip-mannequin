"""Every part cut out of the one body field with clean analytic surfaces (spheres, planes, cones, surfaces of revolution) and rounded edges."""
import sys,json,math,os; sys.path[:0]=['/home/claude/mh']
import numpy as np, manifold3d as m3, trimesh
import conn
from scipy.ndimage import map_coordinates, spline_filter, distance_transform_edt, gaussian_filter
from skimage.measure import marching_cubes
M=m3.Manifold; B=5.0; H=.3; SG=float(os.environ.get("SEAM",".32")); S=float(os.environ.get('STEP','.15')); K=.55
d=np.load('/home/claude/mh/pskin.npz'); s0=np.clip(d['s'],-9,9).astype(np.float32); lo=d['lo']; SF=spline_filter(s0,order=3,output=np.float32); C=json.load(open(os.environ.get('CFG','/home/claude/mh/joints_cfg.json'))); AO=10.
T_=lambda a:math.tan(math.radians(a))
def smax(a,b,k=K): h=np.maximum(k-np.abs(a-b),0)/k; return np.maximum(a,b)+h*h*k*.25
def smin(a,b,k=K): return -smax(-a,-b,k)
class Grid:
    def __init__(g,x0,x1,h0,h1,z0,z1):
        g.o=np.array([x0,h0,z0]); g.n=[int(math.ceil((b-a)/S))+1 for a,b in((x0,x1),(h0,h1),(z0,z1))]
        g.x,g.h,g.z=np.meshgrid(*[(g.o[i]+S*np.arange(g.n[i])).astype(np.float32) for i in range(3)],indexing='ij',sparse=True)
    def full(g): return [np.broadcast_to(a,g.n).astype(np.float32) for a in(g.x,g.h,g.z)]
def body(x,h,z):
    x,h,z=np.broadcast_arrays(x,h,z); c=np.stack([(x-lo[0])/H,(B-h-lo[1])/H,(z-lo[2])/H]).reshape(3,-1).astype(np.float32); out=np.empty(c.shape[1],np.float32)
    for i in range(0,len(out),2000000): out[i:i+2000000]=map_coordinates(SF,c[:,i:i+2000000],order=3,prefilter=False,mode='nearest')
    return out.reshape(x.shape)
def mesh(f,g,tol=.010,extra=None):
    f=np.pad(f,1,constant_values=3.); v,t,_,_=marching_cubes(f,0); v=(v-1)*S+g.o; v=np.c_[v[:,0],-v[:,1],v[:,2]]; m=trimesh.Trimesh(v,t,process=True)
    if m.volume<0: m.invert()
    q=M(m3.Mesh(m.vertices.astype(np.float32),m.faces.astype(np.uint32))); q=max(q.decompose(),key=lambda a:a.volume())
    if extra is not None: q=extra(q)
    q=q.simplify(tol).trim_by_plane((0,-1,0),0); return max(q.decompose(),key=lambda a:a.volume())
sph=lambda x,h,z,c,R:np.sqrt((x-c[0])**2+(h-c[1])**2+(z-c[2])**2)-R
def rrot(x,z,c,a): # point as seen by a part turned by a about the bed normal (a>0: lower end toward +x)
    t=math.radians(a); X,Z=x-c[0],z-c[2]; return c[0]+X*math.cos(t)+Z*math.sin(t), c[2]-X*math.sin(t)+Z*math.cos(t)
def frot(h,z,c,a): # point as seen by a part turned by a about x (a>0: lower end forward)
    t=math.radians(a); Y,Z=h-c[1],z-c[2]; return c[1]+Y*math.cos(t)+Z*math.sin(t), c[2]-Y*math.sin(t)+Z*math.cos(t)
def polyrev(r,x,pts):   # signed distance to a profile (x, r) of a solid turned about the x axis (convex enough, given as r limit against x)
    P=np.array(pts,float); q=np.interp(x,P[:,0],P[:,1]); k=np.interp(x,(P[1:,0]+P[:-1,0])/2,np.diff(P[:,1])/np.maximum(np.diff(P[:,0]),1e-6)); return (r-q)/np.sqrt(1+np.clip(k,-3,3)**2)
def sector(h,z,c,a0,a1):   # a0>a1, degrees from the front, up positive; negative inside
    m=math.radians((a0+a1)/2); w=math.radians(abs(a0-a1)/2); H_,Z=h-c[1],z-c[2]; r=np.sqrt(H_**2+Z**2); a=np.abs((np.arctan2(Z,H_)-m+math.pi)%(2*math.pi)-math.pi)-w
    return np.where(np.abs(a)<math.pi/2,r*np.sin(np.clip(a,-math.pi/2,math.pi/2)),np.sign(a)*r)
def ease(f,g,sg,mask=1.):
    '''soften creases and convex edges. only removes material, so no printed gap gets smaller'''
    f=np.broadcast_to(f,g.n).astype(np.float32); d=np.maximum(f,gaussian_filter(f,sg,mode='nearest'))
    w=np.clip((np.broadcast_to(g.h,g.n)-.8)/.8,0,1)*mask
    return (f+w*(d-f)).astype(np.float32)
def region(x,h,z,E,more=0.):   # upper side of a hinge cut: ball, everything above, and a level or slanted seam. distance, negative inside
    c,R=E['c'],E['R']; u=sph(x,h,z,c,R)
    if E.get('seam'):
        h0,z0,h1,z1=E['seam']; k=(z1-z0)/(h1-h0); n=math.hypot(1,k); u=smin(u,np.maximum((c[2]+z0+k*(h-h0)-z)/n,c[1]-h),.3); u=np.minimum(u,np.maximum(c[2]-z,h-c[1]-2.5))
        return u
    u=np.minimum(u,c[2]-z)
    if E['cap']:
        t=np.clip((x-c[0])/5.,-1.25,1.25); f=c[2]-E['ring']-E.get('dip',0)*(1-t*t); sl=E.get('dip',0)*2*t/5.; u=np.minimum(u,np.maximum((f-z)/np.sqrt(1+sl**2)-more,c[1]-h))
    else: u=np.minimum(u,np.maximum(c[2]-E['ring']-z,h-c[1]))
    return u
def tongue(x,h,z,E):
    c,w=E['c'],E['wt']/2; ex=np.abs(x-c[0]); r=np.sqrt((h-c[1])**2+(z-c[2])**2); bd=E['bend']; far=E['R']+1.6
    A=(-E['stop']-E['slack'],-(180-bd/2-1)) if E['cap'] else (-bd/2-2,-150)
    p=smin(r-E['eye'],np.maximum(sector(h,z,c,*A),r-far),.1)
    if not E['cap']: p=np.minimum(p,np.maximum(sector(h,z,c,-140,-224),r-E['eye']-1.3))
    t=smax(ex-w,p,.25)
    F=E.get('fillet',0); prof=w+np.clip(r-(E['R']-F),0,F+.4); fl=np.maximum(np.maximum((ex-prof)*.8,r-far),np.maximum(sector(h,z,c,*A),E['R']-F-r))
    return np.minimum(t,fl)
def slotflare(x,h,z,E):
    c,w=E['c'],E['wt']/2; ex=np.abs(x-c[0]); r=np.sqrt((h-c[1])**2+(z-c[2])**2); bd=E['bend']; F=E.get('fillet',0); e=.34
    A=(-E['stop'],-(180-bd/2+bd+5)) if E['cap'] else (bd/2+2,-(180+44+E['slack'])); e=SG+.02; q=E['R']-F-e*.42
    return np.maximum(np.maximum((ex-(w+SG-.05+np.clip(r-q+.03,0,F+.43)))*.8,r-E['R']-(1.8 if E['cap'] else 6.)),np.maximum(sector(h,z,c,*A),q-.5-r))
gap=lambda h:SG-.02+.36*np.clip(1-h/.42,0,1.6)       # wider at the bed: one bevel
def slotsweep(x,h,z,c,necks,a0,a1,e=.42,n=8):
    v=None
    for a in np.linspace(a0,a1,n):
        X,Z=rrot(x,z,c,a); r=np.sqrt((h-c[1])**2+(Z-c[2])**2); P=[(c[0]-20,necks[0][1])]+[tuple(p) for p in necks]; f=np.maximum(polyrev(r,X,P)-e,X-c[0]-.5); v=f if v is None else smin(v,f,.3)
    return v
def rnd(info,nm,q,out):
    q=q.trim_by_plane((0,-1,0),.004).translate((0,.004,0)); q=max(q.decompose(),key=lambda a:a.volume())
    if nm=='foot': a=math.radians(C['sole']); q=q.trim_by_plane((0,math.sin(a),math.cos(a)),.0)
    bb=q.bounding_box(); assert bb[1]>-18.5 or nm=='foot',(nm,bb)
    me=q.to_mesh(); t=trimesh.Trimesh(np.asarray(me.vert_properties)[:,:3],np.asarray(me.tri_verts),process=False); t.export(f'{out}/{nm}.stl'); print(nm,(len(t.faces),t.is_watertight,round(t.volume),t.bounds.round(1).tolist()),flush=True)
def drumd(x,h,z,q,Q):  # broad pelvis base about the hip axis
    W,p1,p2,pw=Q['drum']; r=np.sqrt((h-q[1])**2+(z-q[2])**2); t=np.linspace(0,1,41); X=W*(1-t); P=p1+(p2-p1)*(1-(1-t)**pw)**(1/pw)
    e=polyrev(r,np.abs(x),list(zip(X[::-1],P[::-1]))); return smax(e,np.abs(x)-W,.8)
def hands(g,fa,WC):
    """open hand and fist, printed flat on their backs; the wrist stub is the forearm's own section"""
    x,h,z=g.full(); zt=conn.ZC-conn.SEAM; cx=WC[0]; ch=-WC[1]
    k=int(round((conn.ZC-conn.SEAM-g.o[2])/S)); sec=fa[:,:,k][:,:,None]
    stub=np.maximum(np.maximum(sec,z-zt),(zt-4.7)-z)
    def cap(p,q,r):
        p=np.array(p,np.float32);q=np.array(q,np.float32);d=q-p; t=np.clip(((x-p[0])*d[0]+(h-p[1])*d[1]+(z-p[2])*d[2])/d.dot(d),0,1)
        return np.sqrt((x-p[0]-t*d[0])**2+(h-p[1]-t*d[1])**2+(z-p[2]-t*d[2])**2)-r
    flat=lambda f:smax(f,-h,.25)
    # open hand
    f=smin(stub,cap((cx,2.2,zt-4.0),(cx,1.4,zt-6.0),2.3),1.6)
    f=smin(f,smax(cap((cx-1.6,1.2,zt-6.2),(cx+1.6,1.2,zt-6.2),1.7),h-2.7,.5),1.0)
    for i,(dx,L) in enumerate(((-2.25,5.0),(-.75,6.0),(.75,6.3),(2.25,5.4))):
        f=smin(f,cap((cx+dx,.95,zt-6.6),(cx+dx*1.12,.95,zt-6.6-L),.88),.3)
    f=smin(f,cap((cx-2.0,1.3,zt-4.6),(cx-4.4,1.1,zt-8.4),1.05),.6)
    yield 'hand_open',flat(f)
    # fist
    bx=np.maximum(np.maximum(np.abs(x-cx)-2.0,np.abs(h-2.3)-1.3),np.abs(z-(zt-7.3))-2.6)
    out_=np.sqrt(np.maximum(np.abs(x-cx)-2.0,0)**2+np.maximum(np.abs(h-2.3)-1.3,0)**2+np.maximum(np.abs(z-(zt-7.3))-2.6,0)**2)
    f=smin(stub,out_+np.minimum(bx,0)-1.3,1.4)
    for dx in(-1.55,0,1.55): f=smax(f,-cap((cx+dx,6.1,zt-9.0),(cx+dx,4.6,zt-12.0),.55),.3)
    f=smax(f,-cap((cx-4,5.6,zt-9.3),(cx+4,5.6,zt-9.3),.5),.3)
    f=smin(f,cap((cx-2.9,2.6,zt-5.6),(cx-1.0,4.9,zt-8.2),1.05),.5)
    yield 'hand_fist',flat(f)
def main(out='/home/claude/cad-9f56/skins'):
    os.makedirs(out,exist_ok=True); info={}
    Sh=C['shoulder']; c=Sh['c']; E=C['elbow']; f0,f1=Sh['fold']; sl=(f1[0]-f0[0])/(f1[1]-f0[1]); fx=lambda z:f0[0]+(np.clip(z,108,c[2])-f0[1])*sl
    Kn=C['neck']; k=Kn['c']; Wa=C['waist']; zs=Wa['seam']
    def head(x,h,z):
        r=np.sqrt((x-k[0])**2+(h-k[1])**2); r1=Kn['rim']; a=k[2]-np.sqrt(np.maximum(Kn['R']**2-np.minimum(r,r1)**2,0)); a=a+np.maximum(r-r1,0)*T_(Kn['rise']); s_=np.where(r<r1,np.minimum(r,r1)/Kn['R'],0); return (a-z)*np.sqrt(1-s_**2)
    # ---- arm, in its own upright frame
    g=Grid(5.5,21.5,-.45,13,62,138); x,h,z=g.x,g.h,g.z; X,Z=rrot(x,z,c,-AO); b=body(X,h,Z)     # the printed place of this point
    if E.get('bulge'):   # smooth local thickening round the elbow: thicker cheeks beside the slot
        A_,sg=E['bulge']; b=b-A_*np.exp(-((x-E['c'][0])**2+(h-E['c'][1])**2+((z-E['c'][2]-1.5)*.7)**2)/(2*sg*sg)).astype(np.float32)
    b=b-(0 if os.environ.get('NOCONN') else 1.15)*np.exp(-((z-conn.ZC-1.6)/4.2)**2/2).astype(np.float32)*(z<conn.ZC+12)
    sp=sph(x,h,z,c,Sh['R']); arm=np.minimum(sp,np.maximum(fx(Z)+SG/2-X,Z-c[2])); arm=smax(b,arm)
    ua=smax(arm,region(x,h,z,E)); ua=smax(ua,-slotsweep(x,h,z,c,Sh['necks'],-Sh['out'][0]+2,-Sh['out'][1]-1.5),.5); ua=smax(ua,-slotflare(x,h,z,E),.35)
    fa=np.minimum(smax(arm,SG+.03-region(x,h,z,E)),smax(arm,tongue(x,h,z,E),.3)); ua=np.maximum(ua,np.where(h<.5,gap(h)-fa,-9))
    P={}; 
    ua=ease(ua,g,3.2)
    fa=ease(fa,g,2.6,np.clip((np.broadcast_to(z,g.n)-conn.ZC-12)/3,0,1))
    rnd(info,'upper_arm',mesh(ua,g),out)
    if os.environ.get('NOCONN'): rnd(info,'forearm',mesh(fa,g),out)
    else:
        fa=np.broadcast_to(fa,g.n).astype(np.float32); zz=np.broadcast_to(z,g.n)
        low=np.where(zz<conn.ZC+6,fa,9.).astype(np.float32)
        upper=smax(fa,conn.ZC+conn.SEAM-zz,.7); hand=smax(low,zz-(conn.ZC-conn.SEAM),.7)
        w=mesh(upper,g); s_=w.slice(conn.ZC+1.0); bx=s_.bounds(); WC=((bx[0]+bx[2])/2,(bx[1]+bx[3])/2)
        json.dump({'x':WC[0],'h':-WC[1],'z':conn.ZC},open(out+'/wrist.json','w'))
        rnd(info,'forearm',w-conn.socket((WC[0],WC[1],conn.ZC+conn.SEAM),'+z'),out)
        sk=conn.socket((WC[0],WC[1],conn.ZC-conn.SEAM),'-z')
        rnd(info,'hand',mesh(hand,g)-sk,out)
        for nm,hf in hands(g,fa,WC): rnd(info,nm,mesh(hf,g)-sk,out)
    # ---- torso and head (right half, mirrored)
    def both(q): return q+q.mirror((1,0,0))
    g=Grid(-.6,16,-.45,18.5,zs-.6,161); x,h,z=g.x,g.h,g.z; b=body(x,h,z); hd=head(x,h,z)
    X,Z=rrot(x,z,c,0); 
    wc=Wa['c']; SR=Wa['sphere']; wsp=np.where(z<wc[2],sph(x,h,z,wc,SR),-9)   # waist seam: a sphere about the waist pivot, so it can bend every way
    t=smax(b,wsp+Wa['gap'],.5); t=smax(t,SG+.06-hd,.4); t=smax(t,SG-sph(x,h,z,c,Sh['R'])); t=smax(t,np.where(z<c[2]+1,x-fx(z)+SG/2,-9))
    he=smax(b,hd,.4)
    xx,hh,zz=g.full(); HE=np.broadcast_to(he,g.n).astype(np.float32); sw=np.full(g.n,9.,np.float32)
    def samp_he(x_,h_,z_): return map_coordinates(HE,[((np.abs(x_)-g.o[0])/S).ravel(),((h_-g.o[1])/S).ravel(),((z_-g.o[2])/S).ravel()],order=1,mode='constant',cval=9.).reshape(g.n)
    nod,side=Kn['nod'],Kn['side']
    for a in np.linspace(-nod,nod,15):
        h_,z_=frot(hh,zz,k,a); sw=np.minimum(sw,samp_he(xx,h_,z_))
    for a in np.linspace(-side,side,11):
        for x_ in(xx,-xx):
            X_,z_=rrot(x_,zz,k,a); sw=np.minimum(sw,samp_he(X_,hh,z_))
    sw=np.where(zz>k[2]-16,sw,9.).astype(np.float32)
    t=smax(t,(SG+.08-sw).astype(np.float32),1.0); lim=lambda f:np.where(h<.5,f,-9)
    arm=np.maximum(b,np.minimum(sph(x,h,z,c,Sh['R']),np.maximum(fx(z)+SG/2-x,z-c[2]))); t=np.maximum(t,lim(gap(h)-arm)); t=np.maximum(t,lim(gap(h)-he)); t=np.maximum(t,lim(wsp+gap(h)))
    cut=lambda q:q.trim_by_plane((1,0,0),.0007)
    def both(q): q=q.translate((-.0007,0,0)); return q+q.mirror((1,0,0))
    t=ease(t,g,3.2); he=ease(he,g,2.0)
    for nm,f in(('torso',t),('head',he)):
        q=mesh(np.broadcast_to(f,g.n),g,tol=.001,extra=cut); q=max(both(q).simplify(.009).decompose(),key=lambda a:a.volume())
        if nm=='torso' and not os.environ.get('NOCONN'): q=q-conn.socket((0,0,conn.BACK_Z),'-y')
        rnd(info,nm,q,out)
    # ---- thigh
    Q=C['hip']; q=Q['c']; R,R1,(RL,LH,ext)=Q['R'],Q['head'],Q['ledge']; psi=Q['out'][1]; W=Q['drum'][0]; N=C['knee']; A=C['ankle']
    def top(x,h,z,b):     # thigh above the knee: a round head on the hip centre (spherical split), so the leg can open wide
        rho=np.sqrt((h-q[1])**2+(z-q[2])**2)
        low=np.maximum(z-q[2],np.minimum(R-.2-rho,q[0]-x))   # inner half is turned about the flex axis
        led=smax(smax(smax(sph(x,h,z,q,RL),h-LH,.9),smax(W-x,x-Q.get('ledgex',12.6),1.0),.9),q[2]-2-z,.9)
        f=smin(np.minimum(low,sph(x,h,z,q,R)),led,.3)
        f=smax(b,f,1.8); f=smax(f,(.2+.15*np.clip(1-h/.42,0,1.6)-x).astype(np.float32),.9); return smax(f,-slotsweep(x,h,z,q,Q['necks'],2,-psi-1.5,n=20),.6)
    g=Grid(-.3,17.5,-.45,16.5,40,102); x,h,z=g.x,g.h,g.z; b=body(x,h,z); th=top(x,h,z,b); th=np.broadcast_to(th,g.n).astype(np.float32)
    t=smax(th,region(x,h,z,N)); t=smax(t,-slotflare(x,h,z,N),.3); tn=smax(b,tongue(x,h,z,N),.3); shk=np.minimum(smax(th,SG+.03-region(x,h,z,N,-N.get('ringgap',0)*0)),tn)
    t=np.maximum(t,np.where(h<.5,gap(h)-shk,-9))
    t=ease(t,g,2.5,np.clip((np.broadcast_to(z,g.n)-60)/4,0,1)); t=ease(t,g,4.0,np.clip((np.broadcast_to(z,g.n)-78)/4,0,1)*np.clip((np.broadcast_to(g.h,g.n)-9.2)/1.2,0,1))
    rnd(info,'thigh',mesh(t,g),out)
    # ---- pelvis: the body above the leg line and the drum, minus everything the thigh sweeps
    g2=Grid(-.6,17.5,-.45,16.5,74,Wa['c'][2]-3); X2,H2,Z2=g2.full(); 
    def samp(f,x,h,z): return map_coordinates(f,[((x-g.o[0])/S).ravel(),((h-g.o[1])/S).ravel(),((z-g.o[2])/S).ravel()],order=1,mode='constant',cval=9.).reshape(x.shape)
    tt=np.maximum(np.maximum(th,sph(g.x,g.h,g.z,q,15.5)),-g.h); V=samp(np.maximum(th,sph(g.x,g.h,g.z,q,15.5)),X2,np.maximum(H2,-.4),Z2); G0=V-(SG+.30*np.clip(1-H2/.42,0,1.6)); SW=V-.10
    # thigh sweep, 1 deg x 1.5 deg steps (coarser steps left stair-stepped seams), only where it can matter
    b2=body(X2,H2,Z2); act=(b2<1.2)&(Z2<104.); Xa,Ha,Za=X2[act],H2[act],Z2[act]; sa=SW[act]; fl=np.r_[np.arange(ext,Q['flex'][1]+3,1.5),Q['flex'][1]+2]
    for f in fl:
        h_,z1=frot(Ha,Za,q,f)
        for o in np.linspace(0,psi+.5,47):
            Xo,z_=rrot(Xa,z1,q,o); np.minimum(sa,samp(tt,Xo,h_,z_)-.10,out=sa)
    SW=SW.copy(); SW[act]=sa
    dom=smin(q[2]-Z2,drumd(X2,H2,Z2,q,Q)+SG,.3); pe=smax(smax(smax(b2,dom,.3),-sph(X2,H2,Z2,Wa['c'],Wa['sphere']),.8),Z2-(Wa['c'][2]-4),1.0); pe=smax(pe,-np.minimum(G0,SW),.3); pe=smax(pe,R1+SG-sph(X2,H2,Z2,q,0),.3)
    zlim=q[2]-3.2-0.6*np.clip(X2/W,0,1.3)**2                             # short centre: nothing hangs below the panel when spread
    pe=smax(pe,(zlim-Z2).astype(np.float32),.8)
    wmax=3.3+2.5*np.clip(Z2-(q[2]-3.5),0,None)                           # no fins under the middle panel
    pe=smax(pe,np.where(Z2<q[2]-2,np.abs(X2)-wmax,-9).astype(np.float32),.6)
    # centre panel: one analytic side surface (no feather edges where the sweep surface grazed the front), and no midline slit
    wc_=4.75+.04*np.clip(Z2-86,0,None)+5.*np.clip(Z2-(q[2]+5.6),0,None)
    front=np.clip((H2-6.5)/.6,0,1)
    pe=np.where((Z2<q[2]+8)&(H2>6.5),smax(pe,(X2-wc_).astype(np.float32),.5),pe).astype(np.float32)
    k0=int(round((0-g2.o[0])/S)); mir=lambda a:np.concatenate([a[2*k0:k0:-1],a[k0:]],0)   # mirror at x=0 while easing
    f_=mir(pe); w=mir(np.clip((H2-9.2)/1.2,0,1)); f_=f_+w*(np.maximum(f_,gaussian_filter(f_,3.5,mode='nearest'))-f_)   # front face only: the axle roots behind stay full
    fw=mir(np.clip((H2-9.5)/1.,0,1)*np.clip((3.-np.abs(X2))/1.5,0,1)*np.clip((Z2-87)/1.5,0,1)*np.clip((100-Z2)/2,0,1)); f_=f_+fw*(np.minimum(f_,gaussian_filter(f_,(9.,0,0),mode='nearest'))-f_); pe=f_.astype(np.float32); assert pe.shape==V.shape
    q_=mesh(pe,g2,tol=.001,extra=cut); rnd(info,'pelvis',max(both(q_).simplify(.022).decompose(),key=lambda a:a.volume()),out)
    # ---- shin and foot
    g=Grid(1.5,18.5,-.45,31,-.6,54.5); x,h,z=g.x,g.h,g.z; b=np.maximum(body(x,h,z),-3); sole=(-z-.02+(h)*T_(C['sole']))*.999
    leg=smax(b,SG+.03-region(x,h,z,N,N.get('ringgap',0))); leg=np.where(z<30,b,leg); sh=smax(leg,region(x,h,z,A)); sh=smax(sh,-slotflare(x,h,z,A),.3); 
    # human stance: toes turned out 7 deg and a slightly broader forefoot
    xx,hh,zz=np.broadcast_arrays(x,h,z); wt=np.clip((7.2-zz)/2.7,0,1); fw=np.clip((hh-7)/10,0,1); fx0=9.6
    xs=fx0+(xx-.12*np.maximum(hh-5,0)*wt-fx0)/(1+.14*fw*wt); hs=(hh-2.0*np.clip((hh-11)/9,0,1)*wt).astype(np.float32)      # toes 2 mm longer: more margin against falling forward
    bf=np.maximum(body(xs.astype(np.float32),hs,zz),-3)
    b=np.where((zz<7.2)&(hh>5),bf,b)
    ft=np.minimum(smax(b,SG+.03-region(x,h,z,A)),smax(b,tongue(x,h,z,A),.3)); ft=np.where(z>16,9,ft); sh=np.maximum(sh,np.where(h<.5,gap(h)-ft,-9)); sh=np.minimum(sh,np.where(z>30,smax(b,tongue(x,h,z,N),.3),9)); ft=np.maximum(ft,sole)
    rnd(info,'shin',mesh(sh,g),out); rnd(info,'foot',mesh(ft,g),out)
if __name__=='__main__': main()

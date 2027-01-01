"""Split the one smooth body into print-in-place parts. Design axes (x, h, z): h = height above the bed; parts use y = -h."""
import sys; sys.path[:0]=['/home/claude/mh','/home/claude/cad-9f56/gen5']
import numpy as np, manifold3d as m3, math, json, trimesh, base64
from skimage.measure import marching_cubes
M=m3.Manifold; SEG=128; B=5.0; H=.3; SG=.32      # SG: seam gap in the skin
d=np.load('/home/claude/mh/pskin.npz'); s,lo=d['s'],d['lo']; X,Y,Z=[lo[i]+H*np.arange(s.shape[i]) for i in range(3)]
J0={k[2:]:np.array([d[k][0],B-d[k][1],d[k][2]]) for k in d if k.startswith('J_')}
AO=10.                                            # arms out when printed
C=json.load(open('/home/claude/mh/joints_cfg.json'))
def fromfield():
    g=np.maximum(np.maximum(s,(Y-B-.9)[None,:,None]),(.4-1.-Z)[None,None,:]); v,t,_,_=marching_cubes(g,0); v=v*H+lo; t=t[:,::-1]
    m=trimesh.Trimesh(v,t,process=True)
    if m.volume<0: m.invert()
    q=M(m3.Mesh(m.vertices.astype(np.float32),m.faces.astype(np.uint32))); q=max(q.decompose(),key=lambda a:a.volume())
    q=q.translate((0,-B,-.4))^M.cube((200,100.08,400)).translate((-100,-100,-.08)); return q.scale((160/ (q.bounding_box()[5]),)*3) if 0 else q
def T3(c): return (c[0],-c[1],c[2])
def ball(c,R,n=SEG): return M.sphere(R,n).translate(T3(c))
def cyl(c,R,ax,l0,l1,R2=None):   # cylinder along axis through c from l0 to l1 along +axis ('h': up from the bed)
    m=M.cylinder(l1-l0,R,R if R2 is None else R2,SEG).translate((0,0,l0))
    if ax=='x': m=m.rotate((0,90,0))
    if ax=='h': m=m.rotate((90,0,0))
    return m.translate(T3(c))
def box(x0,x1,h0,h1,z0,z1): return M.cube((x1-x0,h1-h0,z1-z0)).translate((x0,-h1,z0))
def rx(m,c,a):   # turn about the x axis through c; a>0 brings the lower end forward (+h)
    p=T3(c); return m.translate((-p[0],-p[1],-p[2])).rotate((-a,0,0)).translate(p)
def rh(m,c,a):   # turn about the bed normal through c; a>0 takes the lower end toward +x
    p=T3(c); return m.translate((-p[0],-p[1],-p[2])).rotate((0,-a,0)).translate(p)
def U(l): return M.batch_boolean(l,m3.OpType.Add)
def hulls(l): return U([M.batch_hull([l[i],l[i+1]]) for i in range(len(l)-1)]) if len(l)>1 else l[0]
def comps(m): return sorted(m.decompose(),key=lambda a:-a.volume())
def pick(m,z=None,f=None):
    """largest piece"""
    return comps(m)[0]
def big(m,v=2.0): return U([c for c in m.decompose() if c.volume()>v])
def cz(m): b=m.bounding_box(); return (b[2]+b[5])/2
def prism_yz(poly,x0,x1):   # poly in (h,z)
    p=np.array([(-h,z) for h,z in poly]); 
    a=.5*np.sum(p[:,0]*np.roll(p[:,1],-1)-p[:,1]*np.roll(p[:,0],-1)); p=p if a>0 else p[::-1]
    return M.extrude(m3.CrossSection([p]),x1-x0).rotate((90,0,90)).translate((x0,0,0))
def limbcut(c,R,front=None,back=None,extra=0,seam=None,more=0,dip=0,half=5.):
    """upper region: everything above c plus the ball. front/back: how far below c the seam runs level on that side.
    seam: (h0,z0,h1,z1) a straight slanted seam in the side view for h > c.h, given from c"""
    e0=extra; up=[ball(c,R+extra),box(-60,60,-5,40,c[2]+(0 if seam is None else 40),200)]
    if seam is not None:
        h0,z0,h1,z1=seam; k=(z1-z0)/(h1-h0); e=extra*math.hypot(1,k); f=lambda q:c[2]+z0+k*(q-h0)-e; hs=c[1]-e0
        up+=[prism_yz([(hs,c[2]+50),(hs,f(hs)),(c[1]+40,f(c[1]+40)),(c[1]+40,c[2]+50)],-60,60),box(-60,60,-5,c[1]+.01,c[2],c[2]+50)]
    if front:
        if not dip: up.append(box(-60,60,c[1]-e0,40,c[2]-front-extra-more,c[2]+30))
        else:
            X_=np.linspace(-1.25,1.25,41); f=lambda t:c[2]-front-dip*(1-t*t)
            low_=m3.CrossSection([np.array([(c[0]+half*t,f(t)) for t in X_]+[(c[0]+half*1.25,c[2]+30),(c[0]-half*1.25,c[2]+30)])])
            if extra: low_=low_.offset(extra+more,m3.JoinType.Round,2,24)
            up.append(M.extrude(low_,40-(c[1]-e0)).rotate((90,0,0)).translate((0,-(c[1]-e0),0)))
    if back: up.append(box(-60,60,-5,c[1]+e0,c[2]-back-extra,c[2]+30))
    return U(up)
def turned(c,pts,n=SEG):   # solid turned about the upright line through c; pts = (radius, z)
    return M.revolve(m3.CrossSection([np.array(pts)]),n).translate((0 if 0 else c[0],-c[1],0))
def flat(m): return m.rotate((-90,0,0))   # height above the bed becomes z
def slab(cs,h0,h1): return M.extrude(cs,h1-h0).translate((0,0,h0)).rotate((90,0,0))
def relieve(P,O,near=None):
    """open every seam near the bed, where the first layers spread"""
    f=flat(O); g=flat(P); b=g.bounding_box(); out=[]
    for h0,h1,d in RELIEF: out.append(slab(f.slice((h0+h1)/2).offset(d,m3.JoinType.Round,2,24),h0-(.5 if h0==0 else 0),h1))
    return P-U(out)
RELIEF=((0,.2,SG+.26),(.2,.36,SG+.10))
def fanp(c,a0,a1,r):
    k=max(2,int(abs(a1-a0)/6)); A=np.radians(np.linspace(a0,a1,k+1)); return [(c[1],c[2])]+[(c[1]+r*math.cos(t),c[2]+r*math.sin(t)) for t in A]
def tongue(E,limb):
    c,R,w=E['c'],E['eye'],E['wt']; x0,x1=c[0]-w/2,c[0]+w/2; far=E['R']+1.6; bd=E['bend']
    t=[cyl(c,R,'x',-w/2,w/2)]
    if E['cap']: t.append(prism_yz(fanp(c,-E['stop']-E['slack'],-(180-bd/2-1),far),x0,x1))
    else: t+=[prism_yz(fanp(c,-bd/2-2,-150,far),x0,x1),prism_yz(fanp(c,-140,-224,R+1.3),x0,x1)]
    return U(t)^limb
def rev(c,pts,e=0):   # solid turned about the x axis through c; pts = (x, r)
    return U([M.cylinder(max(x1-x0,1e-3),r0+e,r1+e,SEG).rotate((0,90,0)).translate((x0,-c[1],c[2])) for (x0,r0),(x1,r1) in zip(pts,pts[1:])])
def main(out='/home/claude/cad-9f56/skins'):
    import os; os.makedirs(out,exist_ok=True)
    body=fromfield().simplify(.010); print('body triangles',body.num_tri()); P={}
    # ---- arms off first (right side, then mirror)
    S=C['shoulder']; c=S['c']; 
    half=body
    cut=ball(c,S['R']+SG); cutm=cut.mirror((1,0,0))
    f0,f1=S['fold']   # line of the armpit fold in the front view (x, z)
    fx=lambda z:f0[0]+(z-f0[1])*(f1[0]-f0[0])/(f1[1]-f0[1]); zz=(108,c[2])
    fold=M.extrude(m3.CrossSection([np.array([(fx(zz[0])-SG/2,zz[0]),(fx(zz[0])+SG/2,zz[0]),(fx(zz[1])+SG/2,zz[1]),(fx(zz[1])-SG/2,zz[1])])]),60).rotate((90,0,0)).translate((0,10,0))
    rest=body-cut-cutm-fold-fold.mirror((1,0,0)); cs=comps(rest)
    trunk=max(cs,key=lambda q:q.volume()); arm=[q for q in cs if q is not trunk and q.bounding_box()[0]>5 and q.volume()>50]
    print('pieces after shoulder cut',[(round(q.volume()),[round(v,1) for v in q.bounding_box()]) for q in cs[:8]])
    top=(body^ball(c,S['R']))^box(0,60,-5,40,0,200)
    arm=[q for q in comps(body-ball(c,S['R'])-fold) if q.bounding_box()[0]>5 and q.volume()>50]
    arm=U(arm+[top]); arm=max(arm.decompose(),key=lambda q:q.volume())
    arm=rh(arm,c,-AO)
    # neck slot in the arm: the neck runs along -x and the arm swings out; angles from straight down
    a0,a1=S['out']; sl=hulls([rh(rev(c,S['necks'],.42),c,-a) for a in np.linspace(a0-2,a1+1.5,9)])
    # ---- elbow
    E=C['elbow']; e=E['c']; P['arm']=arm
    P['upper_arm']=pick((arm^limbcut(e,E['R'],back=E['ring']))-sl); P['forearm']=pick(U([pick(arm-limbcut(e,E['R'],back=E['ring'],extra=SG)),tongue(E,arm)]))
    # ---- neck
    K=C['neck']; k=K['c']
    def headreg(e):
        r1=K['rim']; A=np.linspace(0,math.asin(r1/K['R']),24); R=K['R']; p=[(R*math.sin(t),k[2]-R*math.cos(t)) for t in A]; q=p[-1]
        p=p+[(40,q[1]+(40-q[0])*math.tan(math.radians(K['rise']))),(40,k[2]+90)]; p=p+[(-x_,z_) for x_,z_ in p[::-1] if x_>1e-9]
        cs=m3.CrossSection([np.array(p)]).offset(e,m3.JoinType.Miter,3) if e else m3.CrossSection([np.array(p)])
        return M.revolve(cs^m3.CrossSection([np.array([(0,-500),(500,-500),(500,500),(0,500)])]),SEG).translate((k[0],-k[1],0))
    neckbox=box(-12,12,-5,40,k[2]-K['R']-2,200); P['head']=pick(trunk^headreg(0)^neckbox); trunk=pick(trunk-(headreg(SG)^neckbox))
    # ---- waist
    W=C['waist']; zs=W['seam']; P['torso']=pick(trunk^box(-60,60,-5,40,zs+W['gap'],200)); low=trunk^box(-60,60,-5,40,-5,zs)
    # ---- hips
    Q=C['hip']; q=Q['c']; w=Q['web']; R=Q['R']; psi=Q['out'][1]
    g0,g1=Q['crotch']; xs=np.linspace(0,1,13); prof=[(.16+(w-.16)*t,g1-(g1-g0)*(1-(1-t)**2.2)**(1/2.2)) for t in xs]   # (x, distance from the hip axis)
    q0=(0,q[1],q[2]); core_=rev(q0,[(-.5,g1)]+prof+[(w+.01,0)] if 0 else prof); lowr=U([low^box(w,60,-5,40,-5,200),(low^box(.16,w+.01,-5,40,-5,q[2]-1))-core_]); th=pick(U([c_ for c_ in (lowr-ball(q,R)).decompose() if c_.bounding_box()[2]<20 and c_.volume()>50]+[lowr^ball(q,R)]))
    # room for the thigh's inner top corner as the leg goes out
    th=th-U([rh(box(-60,w,-20,60,q[2],200),q,-a) for a in np.linspace(3,psi,10)])
    pel=low-U([ball(q,R+SG),ball(q,R+SG).mirror((1,0,0))])
    ps=[c_ for c_ in comps(pel) if c_.volume()>1]; print('pelvis pieces',[(round(c_.volume(),1),[round(v,1) for v in c_.bounding_box()]) for c_ in ps[:6]])
    below=box(w-SG,60,-5,40,-5,q[2]); core=low-U([ball(q,R+SG),ball(q,R+SG).mirror((1,0,0)),below,below.mirror((1,0,0))])
    pr=[(max(0,x_-SG),r_-SG*.8) for x_,r_ in prof]; pr=[(0,pr[0][1])]+[p_ for p_ in pr if p_[0]>0]; half_=rev(q0,pr); web_=half_+half_.mirror((1,0,0))
    webb=(low^box(-(w-SG),w-SG,-5,40,-5,q[2]+R)^web_)+(low^box(-(w-SG),w-SG,-5,40,q[2]-.01,q[2]+R))
    P['pelvis']=pick(core+webb)
    # small bevel on the pelvis edge at the front, where the thigh's front arrives when seated
    lowt=th^box(-60,60,q[1],40,q[2]-22,q[2]); P['pelvis']=pick(P['pelvis']-U([rx(t_,q,f) for f in np.linspace(66,Q['flex'][1]+1,6) for t_ in (lowt,lowt.translate((0,-.15,0)))]+[rx(lowt.translate((0,-.15,0)),q,f).mirror((1,0,0)) for f in np.linspace(66,Q['flex'][1]+1,6)]))
    slot=hulls([rh(rev(q,Q['necks'],.42),q,-a) for a in np.linspace(-2,psi+1.5,7)])
    hc=q[1]
    # hidden stop: a lug on the web in a curved pocket of the thigh
    L=Q['lug']; th0=math.radians(L['at']); lh,lz=hc+L['r']*math.cos(th0),q[2]+L['r']*math.sin(th0); u=L['size']/2; dp=L['deep']
    def lug(e,root=True):
        x0=0 if root else w-3
        a=box(x0,w-SG+.01,lh-u-e-dp,lh+u+e,lz-u-e,lz+u+e); b=box(x0,w-SG+dp+e,lh+u-.9-e*0,lh+u+e,lz-u-e,lz+u+e)
        return M.batch_hull([a,b])
    P['lug']=lug(0)
    pk=[]
    for o in (0,3,6,10,15,20,psi): pk.append(hulls([rh(rx(lug(.0,False),q,-f),q,-o) for f in np.linspace(L['ext'],Q['flex'][1]+3,16)]))
    ex=lug(.42,False); pk.append(hulls([rx(ex,q,-f) for f in np.linspace(L['ext']+2.4,Q['flex'][1]+3,16)]))
    P['pocket']=U(pk)
    P['pelvis']=P['pelvis']+(P['lug']^box(0,60,0,40,0,200))+(P['lug'].mirror((1,0,0)))
    th=th-slot-P['pocket']; P['leg0']=th
    # ---- knee, ankle
    N=C['knee']; n=N['c']; P['thigh']=pick(th^limbcut(n,N['R'],front=N['ring'],dip=N['dip'])); leg=pick(th-limbcut(n,N['R'],front=N['ring'],dip=N['dip'],extra=SG,more=N.get('ringgap',0)))
    A=C['ankle']; a=A['c']; P['shin']=pick(U([pick(leg^limbcut(a,A['R'],seam=A['seam'])),tongue(N,th)])); P['foot']=pick(U([pick(leg-limbcut(a,A['R'],seam=A['seam'],extra=SG)),tongue(A,th)]))
    # ---- open the seams at the bed, in the printed pose
    up=lambda m:rh(m,c,AO); S_=C
    def noslot(m,E,z1,back=None):
        k_=E['c']; w_=E['wt']/2+.30; return m-box(k_[0]-w_,k_[0]+w_,-1,1,k_[2]-10,k_[2]+z1)
    dz=lambda E:E['c'][1]*math.tan(math.radians(5+E['bend']/2)) if E['cap'] else E['c'][1]*math.tan(math.radians(44+E['slack']))
    mir=lambda m:m.mirror((1,0,0)); N0=dict(P)
    ua=noslot(N0['upper_arm'],E,dz(E))
    P['torso']=relieve(N0['torso'],U([N0['pelvis'],N0['head'],up(N0['upper_arm']),mir(up(N0['upper_arm']))]))
    P['pelvis']=relieve(N0['pelvis'],U([N0['torso'],N0['thigh'],mir(N0['thigh'])]))
    P['head']=relieve(N0['head'],N0['torso'])
    P['upper_arm']=relieve(relieve(N0['upper_arm'],rh(N0['torso'],c,-AO)),N0['forearm']); P['forearm']=relieve(N0['forearm'],ua)
    P['thigh']=relieve(relieve(N0['thigh'],N0['pelvis']),N0['shin']); P['shin']=relieve(relieve(N0['shin'],noslot(N0['thigh'],N,dz(N))),N0['foot']); P['foot']=relieve(N0['foot'],noslot(N0['shin'],A,dz(A)))
    keep=('torso','pelvis','head','thigh','shin','foot','upper_arm','forearm'); info={}
    for nm in keep:
        m=P[nm].simplify(.003).trim_by_plane((0,-1,0),0)
        if nm=='foot':
            tn=math.tan(math.radians(C.get('sole',0))); m=m-prism_yz([(-1,-9),(-1,-tn),(60,60*tn),(60,-9)],-60,60)
        m=max(m.decompose(),key=lambda q:q.volume()); me=m.to_mesh(); t=trimesh.Trimesh(np.asarray(me.vert_properties)[:,:3],np.asarray(me.tri_verts),process=False)
        t.export(f'{out}/{nm}.stl'); info[nm]=(len(t.faces),t.is_watertight,round(t.volume),t.bounds.round(1).tolist())
    for k_,v in info.items(): print(k_,v)
    return P,body
if __name__=='__main__': main()

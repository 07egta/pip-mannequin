import sys; sys.path.insert(0,'/home/claude/cad-9f56/gen5')
from tools import *
from clash import MS,B,J
import mujoco
RHO=1.24e-3  # g/mm3
def stop(j,sgn,a,b,tol=.01):
    lo,hi=0,30.
    f=lambda d:(MS[a].transform(pose(B,J,{j:sgn*d})[a][:3,:4])^MS[b].transform(pose(B,J,{j:sgn*d})[b][:3,:4])).volume()
    if f(hi)<tol: return sgn*hi
    # first contact by scan
    d=0
    while f(d)<tol and d<30: d+=1
    lo,hi=max(0,d-1),d
    for _ in range(9):
        m=(lo+hi)/2
        if f(m)<tol: lo=m
        else: hi=m
    return round(sgn*lo,2)
STOPS=dict(knee=stop('right_knee',-1,'thigh_r','shin_r'),ankle=stop('right_ankle',-1,'shin_r','foot_r'),hip=stop('right_hip_swing',-1,'pelvis','thigh_r'),waist=stop('waist#x',-1,'torso','pelvis'),waist_back=stop('waist#x',1,'torso','pelvis'),waist_side=stop('waist#y',1,'torso','pelvis'),nod=stop('neck#x',1,'torso','head'),elbow=stop('right_elbow',-1,'upper_arm_r','forearm_r'))
if __name__=='__main__': print('stops',STOPS)
def mass():
    out={}
    for k,b in B.items():
        t=trimesh.Trimesh(b['p'],b['i'],process=True); 
        P=t.vertices; f=t.faces; a,bb,c=P[f[:,0]],P[f[:,1]],P[f[:,2]]
        v=np.einsum('ij,ij->i',a,np.cross(bb,c))/6; V=v.sum(); com=((a+bb+c)/4*v[:,None]).sum(0)/V
        # inertia approx by sampling covariance
        n=0; 
        C=np.zeros((3,3))
        for p,q in ((a,a),(bb,bb),(c,c)): C+=np.einsum('i,ij,ik->jk',v,p,q)*2
        for p,q in ((a,bb),(bb,c),(c,a)): 
            X=np.einsum('i,ij,ik->jk',v,p,q); C+=X+X.T
        C/=20; C-=V*np.outer(com,com); I=np.trace(C)*np.eye(3)-C
        out[k]=(V*RHO,com,I*RHO)
    return out
MA=mass()
def sole_pts(k):
    p=B[k]['p']; t=math.tan(math.radians(SOLE)); d=p[:,2]+p[:,1]*t  # plane z=-y*t
    q=p[d<.03]; from scipy.spatial import ConvexHull
    h=ConvexHull(q[:,:2]); return q[h.vertices]
SOLE=float(__import__('re').search(r"SOLE=([\d.]+)",open('/home/claude/cad-9f56/gen5/gen.py').read()).group(1))
def model(slop=None,fric=0.,dampf=.3,slope=0,dslope=0,lat=0,seed=0,noise=0):
    '''units: g, mm, s -> mujoco in kg,m : scale'''
    s=dict(STOPS); s.update(slop or {})
    rng=np.random.default_rng(seed); nz=lambda:(rng.normal()*noise)
    par={'pelvis':None,'torso':'pelvis','head':'torso'}
    for a in 'rl': par.update({'upper_arm_'+a:'torso','forearm_'+a:'upper_arm_'+a,'thigh_'+a:'pelvis','shin_'+a:'thigh_'+a,'foot_'+a:'shin_'+a})
    ch={}
    for k,p in par.items(): ch.setdefault(p,[]).append(k)
    # joints in terms child rel parent
    def jn(k):
        o=[];S={'r':'right','l':'left'}.get(k[-1])
        def h(n,sg,lo,hi): 
            q,a,_=J[n]; o.append((n,q,a*sg,lo,hi))
        if k=='torso': h('waist#z',-1,-4,4);h('waist#x',-1,s['waist'],s['waist_back']);h('waist#y',-1,-s['waist_side'],s['waist_side'])
        if k=='head': h('neck#z',1,-80,80);h('neck#x',1,-24,s['nod']);h('neck#y',1,-14,14)
        if k.startswith('upper'): h(S+'_shoulder_swing',1,-170,170);h(S+'_shoulder_out',1,-9,75)
        if k.startswith('fore'): h(S+'_elbow',1,s['elbow'],105)
        if k.startswith('thigh'): h(S+'_hip_swing',1,s['hip']+nz(),90);h(S+'_hip_out',1,-1.5,42)
        if k.startswith('shin'): h(S+'_knee',1,s['knee']+nz(),105)
        if k.startswith('foot'): h(S+'_ankle',1,s['ankle']+nz(),50)
        return o
    x=[]
    def body(k,o):
        q=np.zeros(3)
        js=jn(k); org=js[0][1] if js else np.zeros(3)
        x.append(f'<body name="{k}" pos="{" ".join(f"{v/1000:.6f}" for v in org-o)}">')
        if not js: x.append('<freejoint/>')
        for n,p,a,lo,hi in js:
            d=(p-org)/1000
            x.append(f'<joint name="{n}" type="hinge" pos="{d[0]:.6f} {d[1]:.6f} {d[2]:.6f}" axis="{a[0]:.6f} {a[1]:.6f} {a[2]:.6f}" limited="true" range="{lo} {hi}" damping="{dampf*1e-3:.3g}" frictionloss="{fric*1e-3*1e-3*1e3:.3g}" solreflimit="0.003 1" solimplimit="0.98 0.999 0.0005" solreffriction="0.003 1" solimpfriction="0.98 0.999 0.0005"/>')
        m,c,I=MA[k]; c=(c-org)/1000; I=I*1e-9
        x.append(f'<inertial pos="{c[0]:.6f} {c[1]:.6f} {c[2]:.6f}" mass="{m/1000:.8f}" fullinertia="{I[0,0]:.4e} {I[1,1]:.4e} {I[2,2]:.4e} {I[0,1]:.4e} {I[0,2]:.4e} {I[1,2]:.4e}"/>')
        if k.startswith('foot'):
            for i,v in enumerate(sole_pts(k)):
                v=(v-org)/1000; x.append(f'<geom type="sphere" size="0.0002" pos="{v[0]:.6f} {v[1]:.6f} {v[2]+.0002:.6f}" mass="0" contype="1" conaffinity="2" friction="0.35"/>')
        else:
            v=(MA[k][1]-org)/1000; x.append(f'<geom type="sphere" size="0.004" pos="{v[0]:.6f} {v[1]:.6f} {v[2]:.6f}" mass="0" contype="1" conaffinity="2"/>')
        for c_ in ch.get(k,[]): body(c_,org)
        x.append('</body>')
    body('pelvis',np.zeros(3))
    gx=-9.81*math.sin(math.radians(slope))*math.cos(math.radians(dslope)); gy=-9.81*math.sin(math.radians(slope))*math.sin(math.radians(dslope)); gz=-9.81*math.cos(math.radians(slope))
    xml=f'<mujoco><compiler angle="degree" balanceinertia="true" boundmass="1e-9" boundinertia="1e-14"/><option timestep="0.0005" gravity="{gx} {gy} {gz}" integrator="implicitfast" cone="elliptic" impratio="20" iterations="200"/><default><geom solref="0.003 1" solimp="0.98 0.999 0.0002"/></default><worldbody><geom type="plane" size="1 1 .1" contype="2" conaffinity="1" friction="0.35"/>'+''.join(x)+'</worldbody></mujoco>'
    return mujoco.MjModel.from_xml_string(xml)
def run(T=4,push=None,**kw):
    m=model(**kw); d=mujoco.MjData(m)
    d.qpos[2]=.0006; # start sole tilt: rotate about x so sole flat
    a=math.radians(SOLE)
    # initial: whole body tipped so sole is level (lean forward = toward -y : rotate about x by +a)
    d.qpos[3:7]=[math.cos(a/2),math.sin(a/2),0,0]
    mujoco.mj_forward(m,d)
    foot=[g for g in range(m.ngeom) if m.geom_type[g]==2 and m.geom_size[g][0]<.001]
    d.qpos[2]-=min(d.geom_xpos[g][2] for g in foot)-.0003
    n=int(T/m.opt.timestep); tb=m.body('torso').id
    for i in range(n):
        d.xfrc_applied[:]=0
        if push and push[2]<=i*m.opt.timestep<push[2]+push[3]: d.xfrc_applied[tb,:3]=np.array([push[0],push[1],0])*1e-3
        mujoco.mj_step(m,d)
    com=d.subtree_com[1]*1000; fp=np.array([d.geom_xpos[g] for g in foot])*1000
    up=d.xpos[m.body('head').id][2]*1000
    R=lambda k:d.xmat[m.body(k).id].reshape(3,3)
    lean=lambda k:round(math.degrees(math.atan2(-R(k)[1,2],R(k)[2,2])),1)
    return dict(ok=up>120,headz=round(up,1),com=com.round(1),heel=round(fp[:,1].max()-com[1],1),toe=round(com[1]-fp[:,1].min(),1),h=round(com[2],1),lean={k:lean(k) for k in('shin_r','thigh_r','pelvis','torso','head')},speed=float(abs(d.qvel).max()),halfw=round(abs(fp[:,0]).max(),1))
if __name__=='__main__':
    print('mass g',round(sum(v[0] for v in MA.values()),1))
    r=run(); print(r); print('tip deg: back %.1f front %.1f side %.1f'%tuple(math.degrees(math.atan2(a,r['h'])) for a in(r['heel'],r['toe'],r['halfw'])))

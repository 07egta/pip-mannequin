import trimesh,numpy as np
m=trimesh.load('/tmp/r.3mf').to_mesh(); bx=m.bounds.mean(0); y0=m.bounds[0][1]
def b(q):
    V=q.vertices; r=trimesh.Trimesh(np.c_[V[:,0]-bx[0],-V[:,2],V[:,1]-y0],q.faces); r.fix_normals(); return r
ps=[b(q) for q in m.split(only_watertight=False)]
def near(x,z): return min(ps,key=lambda p:np.hypot(p.center_mass[0]-x,p.center_mass[2]-z))
pel=near(0,63); ab=near(0,75); ch=near(0,92.4); th=near(8.6,47.3); sh=near(8.1,20.9); ft=near(8.3,3.1); nk=near(0,105.2); hd=near(0,113); ua=near(-15.1,87); 
T=trimesh.transformations.rotation_matrix
def t(n,a,mv,c,ax,angs):
    out=[]
    for d in angs:
        q=mv.copy(); q.apply_transform(T(np.radians(d),ax,c)); i=trimesh.boolean.intersection([a,q],engine='manifold')
        out.append((d,round(i.volume,2), [] if i.is_empty else i.extents.round(1).tolist()))
    print(n,out)
A=(0,3,5,8,12,16)
t('ankle twist',sh,ft,(8,-2.635,4.7),(0,0,1),A+(-12,)); t('ankle pitch',sh,ft,(8,-2.635,4.7),(1,0,0),(-12,-8,-5,5,8,12))
t('hip twist',pel,th,(8,-2.975,61),(0,0,1),A+(-12,)); t('hip swing',pel,th,(8,-2.975,61),(1,0,0),(-15,-8,-5,5,8,15,60))
t('waist twist',pel,ab,(0,-2.975,68.3),(0,0,1),A); t('spine twist',ch,ab,(0,-2.975,82),(0,0,1),A); t('neck',ch,nk,(0,-2.55,101.5),(0,0,1),A)
t('knee',th,sh,(8,-3.6,33.5),(1,0,0),(-6,-4,-3,-2,0,2,5,8,12,45,88))
fa=near(-18.4,66.8)
def el(a):
  import math
  d=math.radians(10); return None

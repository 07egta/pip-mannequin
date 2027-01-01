import sys; sys.path.insert(0,'/home/claude/cad-9f56/gen6')
from tools import *
M=m3.Manifold; out=[]
def box(a): (x0,x1),(h0,h1),(z0,z1)=a; return M.cube((x1-x0,h1-h0,z1-z0)).translate((x0,-h1,z0))
def flat(m): return m.rotate((-90,0,0))
for k,f in enumerate(('work/j8.json','work/loose.json')):
    B,J=load(f); Y=0
    for nm,parts,zone,dot in (('hip',('pelvis','thigh_r'),((0,30),(-1,40),(77,101)),(11.5,80)),('knee',('thigh_r','shin_r'),((0,30),(-1,40),(38,60)),(8.5,57)),('elbow',('upper_arm_r','forearm_r'),((10,40),(-1,40),(92,114)),(17.5,111))):
        for i,p in enumerate(parts):
            m=man(B[p])^box(zone); m=max(m.decompose(),key=lambda q:q.volume())
            if i==(1 if nm=='hip' else 0):   # dots on top: one = same gap as the figure, two = looser
                for q in range(k+1): m=m-M.cylinder(3,1.0,1.0,32).rotate((90,0,0)).translate((dot[0]+(q-k/2)*3.,-box_top(m,dot) if 0 else 0,dot[1])).translate((0,-(-m.ray_cast((dot[0]+(q-k/2)*3.,-60,dot[1]),(dot[0]+(q-k/2)*3.,5,dot[1]))[0].position[1])+.9+0,0))
            m=flat(m).translate((k*34,Y,0)); me=m.to_mesh(); t=trimesh.Trimesh(np.asarray(me.vert_properties)[:,:3],np.asarray(me.tri_verts)); out.append((f'{nm}_{["0.30","0.40"][k]}_{i}',t))
        Y-=0
    ys=[0,40,80]
    for j in range(3):
        T=[t for n_,t in out[-6:]][2*j:2*j+2]; lo=min(t.bounds[0][1] for t in T); x=min(t.bounds[0][0] for t in T)
        for t in T: t.apply_translation((k*32-x+60,ys[j]-lo+35,0))
S=trimesh.Scene()
for n_,t in out: print(n_,t.is_watertight,t.bounds.round(1).tolist()); S.add_geometry(t,node_name=n_,geom_name=n_)
print('volume cm3',sum(t.volume for _,t in out)/1000)
trimesh.util.concatenate([t for _,t in out]).export('work/jt.stl'); S.export('joint_test_gap.3mf')

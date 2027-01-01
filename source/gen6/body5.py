import trimesh,numpy as np,manifold3d as m3,igl
from scipy.spatial import cKDTree
from scipy.ndimage import binary_dilation
M=m3.Manifold
def man(t): return M(m3.Mesh(t.vertices.astype(np.float32),t.faces.astype(np.uint32)))
def tm(m):
    me=m.to_mesh(); return trimesh.Trimesh(np.asarray(me.vert_properties)[:,:3],np.asarray(me.tri_verts),process=True)
src=trimesh.load('variants/articulated_clean_no_sockets.3mf',force='mesh').split(only_watertight=False)
parts=[tm(man(p).refine_to_length(0.7)) for p in src]
print('faces',sum(len(p.faces) for p in parts),flush=True)
rng=np.random.default_rng(0)
samp=[trimesh.sample.sample_surface(p,int(p.area/0.008),seed=1)[0] for p in parts]
W=[]
for i,p in enumerate(parts):
    d=np.full(len(p.vertices),9.0)
    lo,hi=p.bounds
    for j,s in enumerate(samp):
        if i==j: continue
        s=s[np.all((s>lo-1)&(s<hi+1),1)]
        if not len(s): continue
        dd,_=cKDTree(s).query(p.vertices,distance_upper_bound=1.0,workers=-1)
        d=np.minimum(d,dd)
    W.append(np.clip((0.75-d)/0.25,0,1))
    print('part',i,int((W[-1]>0).sum()),flush=True)
GAPS=[0.20,0.25,0.30,0.35,0.40]
V=[]
for g in GAPS:
    delta=(0.30-g)/2
    out=[]
    for p,w in zip(parts,W):
        v=p.vertices+p.vertex_normals*(delta*w)[:,None]
        v[:,2]=np.maximum(v[:,2],0)
        out.append(trimesh.Trimesh(v,p.faces,process=False))
    if g>0.3:
        # push apart whatever is still closer than g (corners, bends)
        for it in range(6):
            mv=[np.zeros_like(o.vertices) for o in out]
            for i,o in enumerate(out):
                idx=np.nonzero(W[i]>0)[0]
                for j,q in enumerate(out):
                    if i==j or not (np.all(o.bounds[0]<q.bounds[1]+.6) and np.all(q.bounds[0]<o.bounds[1]+.6)): continue
                    d2,_,c=igl.point_mesh_squared_distance(o.vertices[idx],np.asarray(q.vertices,float),np.asarray(q.faces,np.int64))
                    d=np.sqrt(d2); k=(d<g)&(d>1e-6)
                    if k.any():
                        u=(o.vertices[idx[k]]-c[k])/d[k][:,None]
                        step=u*((g+0.004-d[k])*0.5)[:,None]
                        big=np.linalg.norm(step,axis=1)>np.linalg.norm(mv[i][idx[k]],axis=1)
                        mv[i][idx[k][big]]=step[big]
            for o,m_ in zip(out,mv):
                v=o.vertices+m_; v[:,2]=np.maximum(v[:,2],0); o.vertices=v
    ms=[man(o) for o in out]
    gaps=[]
    for i in range(13):
        for j in range(i+1,13):
            a,b=out[i].bounds,out[j].bounds
            if np.all(a[0]<b[1]+.5) and np.all(b[0]<a[1]+.5):
                x=ms[i].min_gap(ms[j],1.0)
                if x<0.99: gaps.append(round(x,3))
    print('gap',g,'closed',sum(o.is_watertight for o in out),'min',min(gaps),'pairs',sorted(gaps),'cm3',round(sum(o.volume for o in out)/1000,1),flush=True)
    V.append(trimesh.util.concatenate(out))
# --- plate: four lengthways (head/foot alternating), one across the top
RES=0.25
def mask(m):
    pts=trimesh.sample.sample_surface(m,400000,seed=2)[0][:,:2]-m.bounds[0][:2]
    n=np.ceil(m.extents[:2]/RES).astype(int)+2
    a=np.zeros(n,bool); ij=(pts/RES).astype(int); a[ij[:,0],ij[:,1]]=True
    from scipy.ndimage import binary_closing,binary_fill_holes
    return binary_fill_holes(binary_closing(a,iterations=3))
def flip(m):
    m=m.copy(); m.apply_transform(trimesh.transformations.rotation_matrix(np.pi,[0,0,1])); return m
placed=[]
GW=int(400/RES); GH=int(170/RES)
occ=np.zeros((GW,GH),bool); r=int(2.5/RES)
yy,xx=np.mgrid[-r:r+1,-r:r+1]; disk=xx*xx+yy*yy<=r*r
for k in range(4):
    m=V[k].copy() if k%2==0 else flip(V[k]); m.apply_translation(-m.bounds[0]); a=mask(m)
    best=None
    for y in range(0,1):
        for x in range(0,GW-a.shape[0]):
            if not (occ[x:x+a.shape[0],y:y+a.shape[1]]&a).any(): best=(x,y); break
    x,y=best; full=np.zeros_like(occ); full[x:x+a.shape[0],y:y+a.shape[1]]=a
    occ|=binary_dilation(full,disk)
    m.apply_translation([x*RES,0,0]); placed.append(m)
width=max(m.bounds[1][0] for m in placed)
last=V[4].copy(); last.apply_transform(trimesh.transformations.rotation_matrix(np.pi/2,[0,0,1])); last.apply_translation(-last.bounds[0])
last.apply_translation([(width-last.extents[0])/2,160+4,0]); placed.append(last)
print('width',round(width,1),'depth',round(last.bounds[1][1],1))
# dots: 1..5 beside each head
def dot(x,y): d=trimesh.creation.cylinder(radius=1.2,height=0.8,sections=24); d.apply_translation([x,y,0.4]); return d
solid=trimesh.util.concatenate(placed)
allpts=trimesh.sample.sample_surface(solid,800000,seed=3)[0][:,:2]; T=cKDTree(allpts)
dots=[]
for k,m in enumerate(placed):
    lo,hi=m.bounds
    if k<4:
        head_y = hi[1] if k%2==0 else lo[1]
        cands=[(x,y) for y in np.arange(head_y-3 if k%2==0 else head_y+3, head_y-40 if k%2==0 else head_y+40, -1.0 if k%2==0 else 1.0) for x in (lo[0]+4,lo[0]+7,hi[0]-18,hi[0]-21)]
    else:
        cands=[(x,y) for y in np.arange(hi[1]+1,hi[1]+30,1.0) for x in np.arange(lo[0]+2,hi[0]-16,3.0)]+[(x,y) for y in np.arange(hi[1]-3,lo[1],-1) for x in np.arange(lo[0],hi[0]-16,3)]
    for x,y in cands:
        row=[(x+q*3.4,y) for q in range(k+1)]
        if all(T.query(p)[0]>3.0 and all(np.hypot(p[0]-a,p[1]-b)>5 for a,b in dots) for p in row): break
    else: raise SystemExit(f'no room for dots {k}')
    dots+=row
scene=trimesh.util.concatenate(placed+[dot(*p) for p in dots])
b=scene.bounds; scene.apply_translation([-b[0][0],-b[0][1],-b[0][2]])
scene.export('/mnt/user-data/outputs/robot_clearance_5.stl')
print('plate',scene.extents.round(1).tolist(),'shells',len(scene.split(only_watertight=False)),'watertight',scene.is_watertight,'g',round(scene.volume*1.24e-3))
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
fig,ax=plt.subplots(figsize=(6,6),dpi=130)
ax.tripcolor(scene.vertices[:,0],scene.vertices[:,1],scene.faces,facecolors=scene.face_normals[:,2]*.5+.4,cmap='gray',vmin=0,vmax=1) if False else None
up=scene.face_normals[:,2]>0; o=np.argsort(scene.triangles_center[up,2])
ax.tripcolor(scene.vertices[:,0],scene.vertices[:,1],scene.faces[up][o],facecolors=scene.face_normals[up][o][:,2]*.6+.3,cmap='gray',vmin=0,vmax=1)
ax.add_patch(plt.Rectangle((scene.extents[0]/2-128,scene.extents[1]/2-128),256,256,fill=False)); ax.set_aspect('equal'); ax.autoscale(); plt.savefig('work/plate5.png')

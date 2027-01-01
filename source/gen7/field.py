"""meshes <-> signed fields on a regular grid in the design frame (x, h=-y, z)"""
import numpy as np,trimesh,manifold3d as m3
from scipy.spatial import cKDTree
from skimage.measure import marching_cubes
M=m3.Manifold
class Grid:
    def __init__(g,x0,x1,h0,h1,z0,z1,S):
        g.S=S; g.o=np.array([x0,h0,z0],float); g.n=[int(round((b-a)/S))+1 for a,b in((x0,x1),(h0,h1),(z0,z1))]
        g.ax=[g.o[i]+S*np.arange(g.n[i]) for i in range(3)]
        g.x,g.h,g.z=[a.astype(np.float32) for a in np.meshgrid(*g.ax,indexing='ij')]
def man(t):
    t=trimesh.Trimesh(t.vertices,t.faces,process=True); q=M(m3.Mesh(np.asarray(t.vertices,np.float32),np.asarray(t.faces,np.uint32)))
    assert q.status()==m3.Error.NoError,q.status(); return q
def tm(q): e=q.to_mesh(); return trimesh.Trimesh(np.asarray(e.vert_properties)[:,:3],np.asarray(e.tri_verts),process=False)
def sdf(q,g,band=1.5):
    """inside by slicing every z level, distance from dense surface samples (point to tangent plane near the surface)"""
    import shapely
    from shapely.geometry import Polygon
    ins=np.zeros(g.n,bool); px,ph=np.meshgrid(g.ax[0],g.ax[1],indexing='ij')
    for k,z in enumerate(g.ax[2]):
        cs=q.slice(float(z)+1e-4)
        v=np.zeros(px.shape,bool)
        for p in cs.to_polygons():
            P=Polygon(np.asarray(p)); v^=shapely.contains_xy(P.buffer(0),px,-ph) if P.is_valid else shapely.contains_xy(shapely.make_valid(P),px,-ph)
        ins[:,:,k]=v
    t=tm(q); lo=np.array([g.ax[0][0],-g.ax[1][-1],g.ax[2][0]])-4; hi=np.array([g.ax[0][-1],-g.ax[1][0],g.ax[2][-1]])+4
    c=q^M.cube(tuple(hi-lo)).translate(tuple(lo)); c=tm(c); n=int(c.area/.006); s,f=trimesh.sample.sample_surface(c,n,seed=1); N=c.face_normals[f]
    ok=((s>lo+.01)&(s<hi-.01)).all(1); s,N=s[ok],N[ok]; T=cKDTree(s)
    P=np.c_[g.x.ravel(),-g.h.ravel(),g.z.ravel()]; d,i=T.query(P,workers=-1)
    e=np.abs(np.einsum('ij,ij->i',P-s[i],N[i])); w=np.clip((d-.15)/.15,0,1); d=e*(1-w)+d*w
    return np.where(ins,-d.reshape(g.n),d.reshape(g.n)).astype(np.float32)
def mesh(f,g,tol=.008):
    f=np.pad(f,1,constant_values=3.); v,t,_,_=marching_cubes(f,0); v=(v-1)*g.S+g.o; v=np.c_[v[:,0],-v[:,1],v[:,2]]
    m=trimesh.Trimesh(v,t,process=True)
    if m.volume<0: m.invert()
    q=man(m).simplify(tol); return max(q.decompose(),key=lambda a:a.volume())

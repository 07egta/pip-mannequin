"""walls thinner than two printed lines (0.84 mm): volume and place, per part"""
import sys,numpy as np; from see import load; from scipy import ndimage as nd; from multiprocessing import Pool
import manifold3d as m3, shapely; from shapely.geometry import Polygon
from mk import M
S=.15
def run(a):
    k,v,f=a; q=M(m3.Mesh(np.asarray(v,np.float32),np.asarray(f,np.uint32))); b=np.array(q.bounding_box()); n=np.ceil((b[3:]-b[:3])/S).astype(int)+8; o=b[:3]-4*S; ax=[o[i]+S*np.arange(n[i]) for i in range(3)]; X,Z=np.meshgrid(ax[0],ax[1],indexing='ij'); V=np.zeros(n,bool)
    for i,z in enumerate(ax[2]):
        for p in q.slice(float(z)+1e-4).to_polygons(): P=Polygon(np.asarray(p)); P=P if P.is_valid else shapely.make_valid(P); V[:,:,i]^=shapely.contains_xy(P,X,Z)
    d=nd.distance_transform_edt(V)*S; r=.36; op=nd.distance_transform_edt(~(d>r))*S<=r+.12; t=V&~op; t=nd.binary_opening(t,iterations=1) ; l,c=nd.label(t); s=nd.sum(t,l,range(1,c+1))*S**3; com=nd.center_of_mass(t,l,range(1,c+1)); out=sorted(((round(float(a),2),(o+S*np.array(m)).round(1).tolist()) for a,m in zip(s,com) if a>.25),reverse=True); return k,out
if __name__=='__main__':
    P=load(); J=[(k,t.vertices,t.faces) for k,t in P.items() if not k.endswith('_l')]
    with Pool(4) as p:
        for k,o in p.imap(run,J,1): print(k,'thin spots',len(o),'(mm3, [x,-h,z])',o[:9])

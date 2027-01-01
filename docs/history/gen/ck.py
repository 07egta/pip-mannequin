import trimesh,numpy as np,sys
s=trimesh.load(sys.argv[1]); g=(s.to_geometry() if hasattr(s,'to_geometry') else s)
ps=g.split(only_watertight=False); print(len(ps),'bodies',np.round(g.extents,1))
for q in ps:
    # first-layer contact
    z=q.bounds[0][2]; t=q.triangles; m=(np.abs(t[:,:,2]-g.bounds[0][2])<1e-3).all(1); a=q.area_faces[m].sum()
    print(np.round(q.centroid,0),'zmin %.3f contact %.1f mm2 vol %.0f wt %s'%(z,a,q.volume,q.is_watertight))

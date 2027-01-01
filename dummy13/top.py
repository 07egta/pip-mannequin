import trimesh,numpy as np,sys
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
m=trimesh.load(sys.argv[1])
el=sys.argv[3]
n=m.face_normals; T=m.triangles
if el=='top': P=T[:,:,:2]; depth=T[:,:,2].mean(1); sh=np.clip(n@[-.3,.4,.87],0,1)
else:
    a=np.radians(35); R=np.array([[1,0,0],[0,np.cos(a),np.sin(a)],[0,-np.sin(a),np.cos(a)]]); Q=T@R.T; P=Q[:,:,:2]; depth=Q[:,:,2].mean(1); sh=np.clip((n@R.T)@[-.3,.4,.87],0,1)
o=np.argsort(depth)
fig,ax=plt.subplots(figsize=(16,16*m.extents[1]/m.extents[0])); ax.add_collection(PolyCollection(P[o],facecolors=plt.cm.gray(.15+.8*sh[o]),edgecolors='none'))
ax.set_aspect('equal'); ax.autoscale(); 
C=m.split(only_watertight=False)
plt.tight_layout(); plt.savefig(sys.argv[2],dpi=110)

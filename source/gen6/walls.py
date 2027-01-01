import sys; sys.path.insert(0,'/home/claude/cad-9f56/gen6')
from tools import *
# thinnest walls: shoot inward from many surface points
B,J=load(sys.argv[1])
import trimesh
for k,b in B.items():
    if k.endswith('_l'): continue
    m=man(b); t=trimesh.Trimesh(b['p'],b['i'],process=True); p,f=trimesh.sample.sample_surface(t,9000,seed=1); n=t.face_normals[f]; d=[]
    for a,q in zip(p,n):
        h=m.ray_cast(tuple(a-q*.02),tuple(a-q*8)); d.append(min((x.distance for x in h),default=9)*1 if h else 9)
    d=np.array(d); d=np.where(d<=1,d*7.98,d) if d.max()<=9.01 and d[d<9].max(initial=0)<=1.01 else d
    i=np.where(d<.75)[0]; print(k,'share under 0.75 mm: %.2f%%'%(100*len(i)/len(p)),end=' ')
    if len(i):
        from scipy.cluster.vq import kmeans2
        q=p[i]; o=np.argsort(d[i])[:400]; seen=[]
        for a in q[o]:
            if all(np.linalg.norm(a-s)>4 for s in seen): seen.append(a)
        for s in seen[:7]: 
            w=d[i][np.linalg.norm(q-s,axis=1)<4]; print('(%.0f,%.0f,%.0f) %.2f n%d'%(s[0],-s[1],s[2],w.min(),len(w)),end='; ')
    print()

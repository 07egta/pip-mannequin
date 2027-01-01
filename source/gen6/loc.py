import sys; sys.path.insert(0,'/home/claude/cad-9f56/gen6')
from tools import *
B,J=load(sys.argv[1]); T={k:trimesh.Trimesh(B[k]['p'],B[k]['i'],process=True) for k in('pelvis','thigh_r')}
for a,b in(('pelvis','thigh_r'),('thigh_r','pelvis')):
    p=trimesh.sample.sample_surface(T[a],300000,seed=1)[0]; bb=T[b].bounds; p=p[((p>bb[0]-.5)&(p<bb[1]+.5)).all(1)]; c,d,t=trimesh.proximity.closest_point(T[b],p); o=np.argsort(d)[:400]; seen=[]
    for i in o:
        if d[i]<.297 and all(np.linalg.norm(p[i]-s)>1.5 for s in seen): seen.append(p[i]); print(a,p[i].round(1),d[i].round(3))

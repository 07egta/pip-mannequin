import sys; sys.path.insert(0,'/home/claude/cad-9f56/gen6')
from tools import *
import itertools
from scipy.spatial import cKDTree
B,J=load(sys.argv[1]); LIM=float(sys.argv[2]) if len(sys.argv)>2 else .295
K=[k for k in B if (len(sys.argv)<4 or any(q in k for q in sys.argv[3].split(","))) and not k.endswith('_l')]; T={k:trimesh.Trimesh(B[k]['p'],B[k]['i'],process=True) for k in K}
S={k:trimesh.sample.sample_surface(T[k],90000,seed=1)[0] for k in K}
for a,b in itertools.combinations(K,2):
    if (T[a].bounds[0]-1>T[b].bounds[1]).any() or (T[b].bounds[0]-1>T[a].bounds[1]).any(): continue
    for p,q in((a,b),(b,a)):
        d,_=cKDTree(S[q]).query(S[p],distance_upper_bound=.7); k=np.where(d<.7)[0]
        if not len(k): continue
        P=S[p][k]; cp,dd,t=trimesh.proximity.closest_point(T[q],P); den=T[p].area/90000; h=-P[:,1]
        bed=h<.2; vert=np.abs((cp-P)[:,1])/np.maximum(dd,1e-6)
        r=f'{p}->{q}: min {dd.min():.3f}  area<{LIM} {(dd<LIM).sum()*den:.1f} mm2 | bed layer min {dd[bed].min() if bed.any() else 9:.2f} | up/down gaps min {dd[vert>.8].min() if (vert>.8).any() else 9:.3f}'
        o=np.where(dd<LIM)[0]; o=o[np.argsort(dd[o])]; seen=[]
        for i in o:
            if all(np.linalg.norm(P[i]-P[s])>2 for s in seen): seen.append(i)
            if len(seen)>=5: break
        w=np.where(bed&(dd<.41))[0]; w=w[np.argsort(dd[w])]; sb=[]
        for i in w:
            if all(np.linalg.norm(P[i]-P[s])>1.5 for s in sb): sb.append(i)
            if len(sb)>=6: break
        r+=' BED '+' '.join('(%.1f,%.2f,%.1f)%.2f'%(P[i][0],h[i],P[i][2],dd[i]) for i in sb)+' | '
        print(r,' '.join('(%.1f,%.1f,%.1f)%.2f'%(P[i][0],h[i],P[i][2],dd[i]) for i in seen))

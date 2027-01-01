import sys,numpy as np,trimesh,manifold3d as m3
m=trimesh.load(sys.argv[1]); P=[p for p in m.split(only_watertight=False) if abs(p.volume)>5]; print('shells',len(P),'watertight',all(p.is_watertight for p in P),'on bed',[round(float(p.bounds[0][2]),3) for p in P])
M=[m3.Manifold(m3.Mesh(p.vertices.astype(np.float32),p.faces.astype(np.uint32))) for p in P]; g0=.15
J=m3.JoinType.Round
for h,e in ((.08,.2),(.24,.1),(.4,.05),(.56,0),(.72,0),(1.2,0),(2,0),(3,0),(4,0),(5,0)):
    S=[q.slice(h).offset(e,J,2,24) for q in M]; w=9;who=None
    for i in range(len(S)):
        for j in range(i+1,len(S)):
            if S[i].is_empty() or S[j].is_empty(): continue
            lo,hi=0,.8
            if (S[i].offset(.8,J,2,24)^S[j]).area()<1e-4: continue
            for _ in range(8):
                q=(lo+hi)/2
                if (S[i].offset(q,J,2,24)^S[j]).area()<1e-4: lo=q
                else: hi=q
            if lo<w: w=lo;who=(i,j)
    print('height %.2f spread %.2f: smallest sideways gap left %.2f'%(h,e,w),who)

"""islands: places where a layer starts in the air (nothing of the same part right below). python3 float.py FIG"""
import sys; A=sys.argv[1:]; sys.argv=['x']
import numpy as np,common,manifold3d as m3; from see import load
P=load(common.W+(A[0] if A else 'fig')+'.pkl'); L=.16
for k,t in P.items():
    if k.endswith('_l'): continue
    m=m3.Manifold(m3.Mesh(np.asarray(t.vertices,np.float32),np.asarray(t.faces,np.uint32))).rotate((-90,0,0)); z0=.1; lo=None; out=[]      # h up
    b=m.bounding_box(); s=1 if abs(b[2])<abs(b[5]) else -1
    if s<0: m=m.rotate((180,0,0)); b=m.bounding_box()
    for i in range(int((b[5])/L)+1):
        c=m.slice(z0+i*L)
        if lo is not None:
            for q in c.decompose():
                if q.area()>.02 and (q^lo).area()<.005: u=q.bounds(); out.append((round(z0+i*L,2),round(q.area(),2),[round(float(v),1) for v in u]))
        lo=c
    print(k,'starts in the air:',out)

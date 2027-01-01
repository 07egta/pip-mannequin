import trimesh,numpy as np,json
from scipy.optimize import least_squares
m=trimesh.load('work/frame.stl'); V=m.vertices; C=m.triangles_center; N=m.face_normals; A=m.area_faces
def fit(x,y,sign,R0,z0=0.0,reach=5.6):
    c=np.array([x,y,z0],float); r=R0
    for tol,ang in ((.6,25),(.35,15),(.2,10),(.12,8),(.08,6),(.08,6)):
        d=C-c; L=np.linalg.norm(d,axis=1)
        s=(L<reach)&(np.abs(L-r)<tol)&(sign*(N*d).sum(1)/(L+1e-9)>np.cos(np.radians(ang)))
        if s.sum()<30: return None
        ids=np.unique(m.faces[s]); P=V[ids]
        P=P[np.abs(np.linalg.norm(P-c,axis=1)-r)<tol]
        res=lambda q:np.linalg.norm(P-q[:3],axis=1)-q[3]
        q=least_squares(res,[*c,r],loss='soft_l1',f_scale=.02).x; c,r=q[:3],q[3]
    e=res(q)
    return dict(c=c.round(2).tolist(),d=round(float(2*r),3),rms=round(float(np.sqrt((e**2).mean())),4),p95=round(float(np.percentile(np.abs(e),95)),4),n=len(P),cover=round(float(A[s].sum()/(4*np.pi*r*r)),2))
balls=[(-60,38),(60,38),(-16.5,32),(-4.5,32),(5.5,32),(16.5,30.5),(-17.5,3.5),(-9.5,3.5),(-1.5,3.5),(7.5,3.5),(12.5,3.5),(17.5,3.5),(-47,-19.5),(47,-19.5),(-47,-30.5),(47,-30.5),(-53.5,-45.5)]
socks=[(-10.5,38.5),(16.5,40.5),(-10.5,18.5),(5.5,19.5),(16.5,19.5),(-50.5,18),(50.5,18),(-33.5,16),(-33.5,10),(33.5,16),(33.5,10),(-49,6),(49,6),(-38.5,-7.5),(38.5,-7.5),(-40,-19.5),(40,-19.5),(-28,-15),(-28,-21.5),(28,-15),(28,-21.5),(-6,-12.5),(6,-12.5),(-6,-25.5),(6,-25.5),(-6,-38.5),(6,-38.5)]
out={}
for nm,L,sg in (('ball',balls,1),('socket',socks,-1)):
    for x,y in L:
        best=None
        for R0 in (2.0,2.5,3.0,3.25,3.5):
            for z0 in (0,):
                f=fit(x,y,sg,R0,z0)
                if f and np.hypot(f['c'][0]-x,f['c'][1]-y)<2.5 and (best is None or f['cover']>best['cover']): best=f
        print(nm,(x,y),best); out[f'{nm} {x} {y}']=best
json.dump(out,open('work/fits.json','w'))
print('z range',V[:,2].min(),V[:,2].max())

import sys; sys.path.insert(0,'/home/claude/cad-9f56/gen6')
from tools import *
from shapely.geometry import Polygon
from shapely.ops import unary_union
from shapely import affinity
# weakest cross-section of each limb: slices square to the limb, both bending directions and twist
def props(P):
    A=0;out=[]
    if P.is_empty: return None
    c=P.centroid; Ix=Iy=0
    for g in (P.geoms if hasattr(P,'geoms') else [P]):
        for r,s in [(g.exterior,1)]+[(i,-1) for i in g.interiors]:
            q=np.array(r.coords)-[c.x,c.y]; x,y=q[:,0],q[:,1]; cr=x[:-1]*y[1:]-x[1:]*y[:-1]; sg=np.sign(cr.sum())*s
            Ix+=sg*((y[:-1]**2+y[:-1]*y[1:]+y[1:]**2)*cr).sum()/12; Iy+=sg*((x[:-1]**2+x[:-1]*x[1:]+x[1:]**2)*cr).sum()/12
    b=P.bounds; ex=max(b[2]-c.x,c.x-b[0]); ey=max(b[3]-c.y,c.y-b[1])
    return P.area,Ix/ey,Iy/ex,(Ix+Iy)/math.hypot(ex,ey)   # area, W fore-aft, W sideways, rough twist modulus
def sec(b,o,n,u,v):
    t=trimesh.Trimesh(b['p'],b['i'],process=True); s=t.section(plane_origin=o,plane_normal=n)
    if s is None: return Polygon()
    L=[Polygon(np.c_[l@u,l@v]).buffer(0) for l in s.discrete if len(l)>3]; L.sort(key=lambda p:-p.area); R=Polygon()
    for p in L: R=R.symmetric_difference(p)
    return R
if __name__=='__main__':
    B,J=load(sys.argv[1]); X,Y,Z=np.eye(3); a=math.radians(10); d=np.array([math.sin(a),0,-math.cos(a)]); e=np.array([math.cos(a),0,math.sin(a)])
    for nm,z0,z1 in (('thigh_r',44,82),('shin_r',10,52),('foot_r',4,11),('upper_arm_r',100,120),('forearm_r',84,104)):
        best={}
        for z in np.arange(z0,z1,.5):
            if 'arm' in nm:
                w=J['right_shoulder_out'][0]; o=w+d*((w[2]-z)/math.cos(a)); P=sec(B[nm],o,d,e,-Y)
            else: P=sec(B[nm],np.array([0,0,z]),Z,X,-Y)
            r=props(P)
            if r is None: continue
            for k,v in zip(('area','fore','side','twist'),r):
                if k not in best or v<best[k][0]: best[k]=(round(v,1),float(z))
        print(nm,best)
    r=props(sec(B['foot_r'],np.array([0,-14,0]),Y,X,Z)); print('foot across layers at h14',[round(x,1) for x in r])

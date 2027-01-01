"""tightest way to put five figures (alternately head up and head down) on the plate: free offsets, then the whole row turned"""
import numpy as np,math,json; from files import *; import shapely; from shapely.geometry import MultiPolygon,Polygon; from shapely.affinity import translate as tr,rotate as ro; from multiprocessing import Pool
GAP=2.1
u=M.batch_boolean([lay(v) for v in figure(os.environ.get('OUTLINE','fig')).values()],m3.OpType.Add).project(); u=shapely.unary_union([Polygon(p) for p in u.to_polygons() if len(p)>3]).simplify(.15); u=max(u.geoms,key=lambda g:g.area) if 0 else u
c=shapely.box(*u.bounds).centroid; u=tr(u,-c.x,-c.y); d=ro(u,180,origin=(0,0)); ug=u.buffer(GAP,quad_segs=4); dg=d.buffer(GAP,quad_segs=4); [shapely.prepare(a) for a in(ug,dg)]
Y=np.arange(-96,97,4.)
def first(a):
    k,y=a; A,B=((ug,d),(dg,u),(ug,u))[k]; x=70.
    while x>8 and not A.intersects(tr(B,x-.5,y)): x-=.5
    return x
if __name__=='__main__':
    with Pool(2) as p: R=np.array(p.map(first,[(k,y) for k in range(3) for y in Y],8)).reshape(3,-1)
    hull=np.array(u.convex_hull.exterior.coords); hd=-hull; best=None; TH=np.radians(np.arange(-90,90,1.5)); dirs=np.stack([np.cos(TH),np.sin(TH)],1)
    eu=(hull@dirs.T).max(0),(hull@dirs.T).min(0); ed=-eu[1],-eu[0]; n=len(TH); q=60
    for i,y1 in enumerate(Y):
        for j,y2 in enumerate(Y):
            x1,x2=R[0,i],R[1,j]; s=y1+y2
            if abs(s)<96: x2=max(x2,np.interp(s,Y,R[2])-x1)
            P=[(0,0),(x1,y1),(x1+x2,s),(2*x1+x2,y1+s),(2*(x1+x2),2*s)]; pr=np.array(P)@dirs.T; hi=np.max([pr[k]+(eu,ed)[k%2][0] for k in range(5)],0); lo=np.min([pr[k]+(eu,ed)[k%2][1] for k in range(5)],0); e=hi-lo; m=np.maximum(e,np.roll(e,-q)); t=m.argmin()
            if best is None or m[t]<best[0]: best=(float(m[t]),P,float(np.degrees(TH[t])))
    print(best); json.dump(dict(size=best[0],pos=[[float(a) for a in p] for p in best[1]],turn=-best[2],gap=GAP),open('plate5.json','w'))

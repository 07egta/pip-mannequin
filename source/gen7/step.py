"""STEP files.  python3 step.py body   -> variants/robot_nurbs.step  : the outer body as solids bounded by the NURBS surfaces themselves (seams are plain cuts, no joints inside)
                python3 step.py parts FIG -> variants/robot_parts.step: the 19 printed parts with their joints, as solids with flat facets"""
import sys; A=sys.argv[1:]; sys.argv=['x']
import numpy as np,math,time
from OCP.gp import gp_Pnt,gp_Ax2,gp_Dir,gp_Ax1,gp_Trsf,gp_Vec,gp_Pln
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeFace as MF,BRepBuilderAPI_Sewing,BRepBuilderAPI_MakeSolid,BRepBuilderAPI_MakeEdge as ME,BRepBuilderAPI_MakeWire as MW,BRepBuilderAPI_Transform
from OCP.BRepAlgoAPI import BRepAlgoAPI_Common as Com,BRepAlgoAPI_Cut as Cut,BRepAlgoAPI_Fuse as Fus
from OCP.BRepPrimAPI import BRepPrimAPI_MakeBox as Box,BRepPrimAPI_MakeSphere as Sph,BRepPrimAPI_MakeRevol as Rev
from OCP.BRepOffsetAPI import BRepOffsetAPI_ThruSections
from OCP.TopExp import TopExp_Explorer; from OCP.TopAbs import TopAbs_SOLID,TopAbs_SHELL,TopAbs_FACE,TopAbs_EDGE; from OCP.TopoDS import TopoDS,TopoDS_Compound; from OCP.BRep import BRep_Builder
from OCP.GProp import GProp_GProps; from OCP.BRepGProp import BRepGProp; from OCP.BRepCheck import BRepCheck_Analyzer
T0=time.time()
def vol(s): g=GProp_GProps(); BRepGProp.VolumeProperties_s(s,g); return g.Mass()
def subs(s,k,cast):
    e=TopExp_Explorer(s,k); o=[]
    while e.More(): o.append(cast(e.Current())); e.Next()
    return o
def solids(s): return subs(s,TopAbs_SOLID,TopoDS.Solid_s if hasattr(TopoDS,'Solid_s') else TopoDS.Solid)
def closed(S):      # surface, closed round u, plus a lid at each end -> solid
    u0,u1,v0,v1=S.Bounds(); w=BRepBuilderAPI_Sewing(1e-3); w.Add(MF(S,1e-6).Face())
    for v in(v0,v1):
        W=MW(ME(S.VIso(v)).Edge()).Wire(); P=np.array([(lambda p:(p.X(),p.Y(),p.Z()))(S.Value(float(u),v)) for u in np.linspace(u0,u1,60,endpoint=False)]); c=P.mean(0)
        t=BRepOffsetAPI_ThruSections(False,True,1e-6)      # a cone from the rim to the middle of the hole
        from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeVertex; t.AddWire(W); t.AddVertex(BRepBuilderAPI_MakeVertex(gp_Pnt(*map(float,c))).Vertex()); t.Build(); w.Add(t.Shape())
    w.Perform(); sh=subs(w.SewedShape(),TopAbs_SHELL,TopoDS.Shell_s if hasattr(TopoDS,'Shell_s') else TopoDS.Shell); assert len(sh)==1,len(sh); m=BRepBuilderAPI_MakeSolid(sh[0]).Solid()
    return m.Reversed() if vol(m)<0 else m
def box(x0,x1,h0,h1,z0,z1): return Box(gp_Pnt(x0,-h1,z0),gp_Pnt(x1,-h0,z1)).Shape()
def ball(c,r): return Sph(gp_Pnt(c[0],-c[1],c[2]),r).Shape()
def place(s,M): t=gp_Trsf(); F=np.diag([1,-1,1.]); R=F@M[:,:3]@F; d=F@M[:,3]; t.SetValues(*map(float,(*R[0],d[0],*R[1],d[1],*R[2],d[2]))); return BRepBuilderAPI_Transform(s,t,True).Shape()
def mirror(s): t=gp_Trsf(); t.SetMirror(gp_Ax2(gp_Pnt(0,0,0),gp_Dir(1,0,0))); return BRepBuilderAPI_Transform(s,t,True).Shape()
def com(a,b): return Com(a,b).Shape()
def cut(a,b): return Cut(a,b).Shape()
def revolved(pts,c):      # closed outline (r, z) turned about the vertical line through c
    P=[gp_Pnt(c[0]+r,-c[1],z) for r,z in pts]; W=MW()
    for a,b in zip(P,P[1:]+P[:1]): W.Add(ME(a,b).Edge())
    return Rev(MF(W.Wire()).Face(),gp_Ax1(gp_Pnt(c[0],-c[1],0),gp_Dir(0,0,1))).Shape()
def body():
    import parts as P; I=np.c_[np.eye(3),np.zeros(3)]; o={}; L=99
    s={n:closed(P.tube(n).occ()) for n in('leg','arm','trunk')}; print('tubes %.0fs'%(time.time()-T0),flush=True); s.update({n:closed(P.blob(n).occ()) for n in('head','chest','shoulder','hip','foot','hand','cuff')}); print('ends %.0fs'%(time.time()-T0),{k:round(vol(v)) for k,v in s.items()},flush=True)
    nk,sh,hip=P.nk,P.sh,P.hip; c=nk['c']; R=nk['R']; m=nk['rim']; a=np.linspace(0,math.asin(m/R),13); g=.36; prof=lambda d:[(0,60.)]+[((R+d)*math.sin(t),c[2]-(R+d)*math.cos(t)) for t in a]+[(20.,c[2]-(R+d)*math.cos(a[-1])-(20-(R+d)*math.sin(a[-1]))*math.tan(math.radians(-nk['rise']))),(20.,60.)]
    o['head']=com(cut(s['head'],revolved(prof(0),c)),box(-L,L,0,L,120,L*2)); k=.3; q=sh['c']
    t=com(com(s['chest'],box(-13.4,13.4,0,L,107,160)),revolved(prof(g),c))
    for e in(1,-1): t=cut(cut(t,ball((e*q[0],q[1],q[2]),sh['R']+k)),box(*sorted((e*13.,e*40)),-9,L,100,q[2]))
    o['chest']=t; w=P.wa; W=ball(w['c'],w['R']); W_=ball(w['c'],w['R']+k); o['belly']=com(com(s['trunk'],box(-13.4,13.4,0,L,89,107)),W); RT,_,RO=P.HIPTOP; u=hip['c']; B=lambda d:ball((u[0]+RO,u[1]+1.5,u[2]+.3),RT+d); lg=com(s['leg'],box(.3,L,0,L,62.6,86))
    hp=com(com(s['hip'],box(.3,L,0,L,86,120)),B(0)); pv=cut(com(s['trunk'],box(-L,L,0,L,86.2,106.7)),W_)
    for m_ in(lambda b:b,mirror): pv=cut(pv,m_(B(k)))
    o['pelvis']=pv; lim={}; ac,aR=P.an['c'],P.an['R']
    def cupr(d): a=np.linspace(-math.pi/2,0,13); return revolved([(0,ac[2]-aR-d)]+[((aR+d)*math.cos(t),ac[2]+(aR+d)*math.sin(t)) for t in a[1:]]+[(aR+d+.8*8,ac[2]+8),(0,ac[2]+8)],ac)      # the lower end of the shin is a ball in the top of the foot
    lim['hip']=hp; lim['thigh']=lg; lim['knee']=com(s['leg'],box(-L,L,0,L,39.5,62.3)); sk=com(s['leg'],box(-L,L,0,L,8.,39.2)); lim['shin']=Fus(com(sk,box(-L,L,0,L,16.,39.2)),com(com(sk,cupr(0)),box(-L,L,0,L,8.,16.))).Shape()
    ft=cut(com(s['foot'],box(-L,L,0,L,.3,13.4)),place(cupr(k),P.inv(P.R3(P.Tz(-P.an['toeout']),ac)))); lim['foot']=place(ft,P.R3(P.Tz(-P.an['toeout']),ac))      # the feet point straight ahead, as after printing
    ar=P.ARMP; up=lambda b:place(b,P.inv(ar)); lim['shoulder']=place(com(s['shoulder'],box(-L,L,0,L,112.5,160)),ar); lim['shoulder']=Fus(com(lim['shoulder'],ball(q,sh['R'])),com(lim['shoulder'],box(13.3,L,-9,L,90,q[2]))).Shape()
    lim['upper_arm']=place(com(s['arm'],box(-L,L,0,L,95.2,112.2)),ar); wc,wR=P.wr['c'],P.wr['R']; lim['forearm']=place(com(s['cuff'],box(-L,L,0,L,70,94.9)),ar); lim['hand']=place(cut(com(s['hand'],box(-L,L,0,L,50,80.3)),ball(wc,wR+k)),ar)
    for n,b in lim.items(): o[n+'_r']=b; o[n+'_l']=mirror(b)
    return o
def write(o,path):
    from OCP.STEPControl import STEPControl_Writer,STEPControl_AsIs; from OCP.STEPCAFControl import STEPCAFControl_Writer; from OCP.TDocStd import TDocStd_Document; from OCP.TCollection import TCollection_ExtendedString as X; from OCP.XCAFDoc import XCAFDoc_DocumentTool; from OCP.TDataStd import TDataStd_Name
    d=TDocStd_Document(X('d')); t=XCAFDoc_DocumentTool.ShapeTool_s(d.Main())
    for n,b in o.items():
        for i,q in enumerate(sorted(solids(b),key=vol)[::-1]):
            if i and vol(q)<1: continue
            l=t.AddShape(q,False); TDataStd_Name.Set_s(l,X(n+(f'_{i}' if i else '')))
    w=STEPCAFControl_Writer(); w.Transfer(d,STEPControl_AsIs); return w.Write(path)
def tess(o,tol=.03):
    from OCP.BRepMesh import BRepMesh_IncrementalMesh; from OCP.BRep import BRep_Tool; from OCP.TopLoc import TopLoc_Location; import trimesh; R={}
    for n,b in o.items():
        BRepMesh_IncrementalMesh(b,tol,False,.2); V,F,k=[],[],0
        for f in subs(b,TopAbs_FACE,TopoDS.Face_s if hasattr(TopoDS,'Face_s') else TopoDS.Face):
            l=TopLoc_Location(); t=BRep_Tool.Triangulation_s(f,l)
            if t is None: continue
            T=l.Transformation(); p=[t.Node(i+1).Transformed(T) for i in range(t.NbNodes())]; q=np.array([t.Triangle(i+1).Get() for i in range(t.NbTriangles())])-1; V.append([(a.X(),a.Y(),a.Z()) for a in p]); F.append((q if int(f.Orientation())==0 else q[:,::-1])+k); k+=len(p)
        R[n]=trimesh.Trimesh(np.concatenate(V),np.concatenate(F),process=False)
    return R
def facets(fig,path,tol=.05):      # hand-written STEP: each printed part is one closed solid of flat triangles that share corners and edges
    import common,manifold3d as m3; from see import load; L=[]; n=[0]
    def e(t): n[0]+=1; L.append(f'#{n[0]}={t};'); return n[0]
    f3=lambda v:','.join(f'{x:.5g}' if abs(x)>1e-9 else '0.' for x in v).replace('e','E'); f3=lambda v:','.join((lambda q:q if '.' in q else q+'.')(f'{x:.5f}'.rstrip('0')) for x in v)
    ac=e("APPLICATION_CONTEXT('automotive design')"); e(f"APPLICATION_PROTOCOL_DEFINITION('international standard','automotive_design',2000,#{ac})"); pc=e(f"PRODUCT_CONTEXT('',#{ac},'mechanical')"); dc=e(f"PRODUCT_DEFINITION_CONTEXT('part definition',#{ac},'design')")
    u=e("(LENGTH_UNIT()NAMED_UNIT(*)SI_UNIT(.MILLI.,.METRE.))"); a=e("(NAMED_UNIT(*)PLANE_ANGLE_UNIT()SI_UNIT($,.RADIAN.))"); sr=e("(NAMED_UNIT(*)SI_UNIT($,.STERADIAN.)SOLID_ANGLE_UNIT())"); un=e(f"UNCERTAINTY_MEASURE_WITH_UNIT(LENGTH_MEASURE(1.E-4),#{u},'distance_accuracy_value','')"); cx=e(f"(GEOMETRIC_REPRESENTATION_CONTEXT(3)GLOBAL_UNCERTAINTY_ASSIGNED_CONTEXT((#{un}))GLOBAL_UNIT_ASSIGNED_CONTEXT((#{u},#{a},#{sr}))REPRESENTATION_CONTEXT('',''))")
    tot=0
    for k,t in load(common.W+fig+'.pkl').items():
        m=m3.Manifold(m3.Mesh(np.asarray(t.vertices,np.float32),np.asarray(t.faces,np.uint32))).simplify(tol); q=m.to_mesh(); V=np.asarray(q.vert_properties,float)[:,:3]; F=np.asarray(q.tri_verts); tot+=len(F); print(k,len(t.faces),'->',len(F),'volume %.1f -> %.1f'%(t.volume,m.volume()))
        pt=[e(f"CARTESIAN_POINT('',({f3(v)}))") for v in V]; vx=[e(f"VERTEX_POINT('',#{p})") for p in pt]; E={}; fc=[]
        for f in F:
            ab,ac_=V[f[1]]-V[f[0]],V[f[2]]-V[f[0]]; nn=np.cross(ab,ac_); N_=np.linalg.norm(nn); nn=nn/N_; r=ab/np.linalg.norm(ab); o=[]
            for i,j in((f[0],f[1]),(f[1],f[2]),(f[2],f[0])):
                key=(min(i,j),max(i,j))
                if key not in E: d=V[key[1]]-V[key[0]]; l=np.linalg.norm(d); D_=e(f"DIRECTION('',({f3(d/l)}))"); w=e(f"VECTOR('',#{D_},1.)"); ln=e(f"LINE('',#{pt[key[0]]},#{w})"); E[key]=e(f"EDGE_CURVE('',#{vx[key[0]]},#{vx[key[1]]},#{ln},.T.)")
                o.append(e(f"ORIENTED_EDGE('',*,*,#{E[key]},{'.T.' if i==key[0] else '.F.'})"))
            lp=e("EDGE_LOOP('',("+','.join(f'#{x}' for x in o)+"))"); b=e(f"FACE_OUTER_BOUND('',#{lp},.T.)"); z=e(f"DIRECTION('',({f3(nn)}))"); x=e(f"DIRECTION('',({f3(r)}))"); ax=e(f"AXIS2_PLACEMENT_3D('',#{pt[f[0]]},#{z},#{x})"); fc.append(e(f"ADVANCED_FACE('',(#{b}),#{e(f'''PLANE('',#{ax})''')},.T.)"))
        sh=e("CLOSED_SHELL('',("+','.join(f'#{x}' for x in fc)+"))"); so=e(f"MANIFOLD_SOLID_BREP('{k}',#{sh})"); rp=e(f"ADVANCED_BREP_SHAPE_REPRESENTATION('{k}',(#{so}),#{cx})"); pr=e(f"PRODUCT('{k}','{k}','',(#{pc}))"); pf=e(f"PRODUCT_DEFINITION_FORMATION('','',#{pr})"); pd=e(f"PRODUCT_DEFINITION('design','',#{pf},#{dc})"); ps=e(f"PRODUCT_DEFINITION_SHAPE('','',#{pd})"); e(f"SHAPE_DEFINITION_REPRESENTATION(#{ps},#{rp})")
    open(path,'w').write("ISO-10303-21;\nHEADER;\nFILE_DESCRIPTION(('19 printed parts'),'2;1');\nFILE_NAME('robot_parts','',(''),(''),'','','');\nFILE_SCHEMA(('AUTOMOTIVE_DESIGN { 1 0 10303 214 1 1 1 1 }'));\nENDSEC;\nDATA;\n"+'\n'.join(L)+"\nENDSEC;\nEND-ISO-10303-21;\n"); print('triangles',tot)
def check(path):      # read it back as another program would
    from OCP.STEPControl import STEPControl_Reader; r=STEPControl_Reader(); print('read',r.ReadFile(path)); r.TransferRoots(); s=r.OneShape(); q=solids(s); print(path,'solids',len(q),'volume %.0f mm3'%sum(vol(a) for a in q),'valid',[BRepCheck_Analyzer(a).IsValid() for a in q].count(True))
def main():
    if A[:1]==['parts']: return facets(A[1] if len(A)>1 else 'fig','../../variants/robot_parts.step',float(A[2]) if len(A)>2 else .05)
    if A[:1]==['check']: return [check('../../variants/'+n+'.step') for n in A[1:]]
    o=body(); print('cut %.0fs'%(time.time()-T0),flush=True)
    for n,b in o.items():
        if not n.endswith('_l'): print(n,'solids',[round(vol(q),1) for q in solids(b)],'valid',BRepCheck_Analyzer(b).IsValid(),'faces',len(subs(b,TopAbs_FACE,lambda x:x)))
    print(write(o,'../../variants/robot_nurbs.step')); import pickle; R=tess(o); pickle.dump({k:(m.vertices,m.faces) for k,m in R.items()},open('build/step_tess.pkl','wb')); print('%.0fs'%(time.time()-T0))
if __name__=='__main__': main()

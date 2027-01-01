"""everything that is shipped: the figure (STL, 3MF), the Dummy 13 wrist version, the foot stand, the plate with five clearances"""
import sys,os,math,json,zipfile,shutil,numpy as np,trimesh,manifold3d as m3; import common
from common import W as WORK; from see import load,pose; from check import man; from spec import *; from mk import M,R3,Rh,inv
ROOT=os.path.normpath(os.path.join(common.HERE,'..','..'))+'/'
sys.path.append(ROOT+'dummy13'); import params as D13
tm=lambda m:(lambda e:trimesh.Trimesh(np.asarray(e.vert_properties)[:,:3],np.asarray(e.tri_verts),process=False))(m.to_mesh())
lay=lambda m:m.rotate((-90,0,0))                     # figure axes (x,-h,z) -> lying on the bed (x,z,h)
def figure(f): return {k:man(t) for k,t in load(WORK+f+'.pkl').items()}
def volume_ok(d): return all(tm(v).is_watertight and len(v.decompose())==1 and v.volume()>0 for v in d)
# ---- 3MF with the settings inside (Bambu/Orca/Flash and Prusa readers)
def write3mf(fn,name,parts,bed=180):
    b=np.array([v.bounding_box() for _,v in parts]); lo,hi=b[:,:3].min(0),b[:,3:].max(0); off=np.array([bed/2-(lo[0]+hi[0])/2,bed/2-(lo[1]+hi[1])/2,-lo[2]]); V=[];F=[];n=0;vol=[]
    for pn,v in parts: t=tm(v.translate(tuple(off))); vol.append((pn,sum(map(len,F)),sum(map(len,F))+len(t.faces)-1)); F.append(t.faces+n); V.append(t.vertices); n+=len(t.vertices)
    V,F=np.concatenate(V),np.concatenate(F); H='<?xml version="1.0" encoding="UTF-8"?>\n'
    B=dict(wall_loops='6',sparse_infill_density='100%',sparse_infill_pattern='zig-zag',layer_height='0.16',enable_support='0',brim_type='no_brim',elefant_foot_compensation='0.15'); P=dict(perimeters='6',fill_density='100%',fill_pattern='rectilinear',layer_height='0.16',support_material='0',brim_width='0',elefant_foot_compensation='0.15')
    Z={'[Content_Types].xml':H+'<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/><Default Extension="config" ContentType="text/xml"/><Default Extension="xml" ContentType="text/xml"/></Types>',
     '_rels/.rels':H+'<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Target="/3D/3dmodel.model" Id="rel0" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>',
     '3D/3dmodel.model':H+'<model unit="millimeter" xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02"><resources><basematerials id="1"><base name="PLA" displaycolor="#e8e2d6"/></basematerials>'+f'<object id="2" name="{name}" type="model" pid="1" pindex="0"><mesh><vertices>'+''.join('<vertex x="%.4f" y="%.4f" z="%.4f"/>'%tuple(p) for p in V)+'</vertices><triangles>'+''.join('<triangle v1="%d" v2="%d" v3="%d"/>'%tuple(f) for f in F)+'</triangles></mesh></object></resources><build><item objectid="2"/></build></model>',
     'Metadata/model_settings.config':H+f'<config><object id="2"><metadata key="name" value="{name}"/>'+''.join(f'<metadata key="{a}" value="{b}"/>' for a,b in B.items())+f'<part id="2" subtype="normal_part"><metadata key="name" value="{name}"/></part></object></config>',
     'Metadata/Slic3r_PE_model.config':H+f'<config><object id="2"><metadata type="object" key="name" value="{name}"/>'+''.join(f'<metadata type="object" key="{a}" value="{b}"/>' for a,b in P.items())+''.join(f'<volume firstid="{a}" lastid="{b}"><metadata type="volume" key="name" value="{pn}"/></volume>' for pn,a,b in vol)+'</object></config>'}
    with zipfile.ZipFile(fn,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z: [z.writestr(k,v) for k,v in Z.items()]
def writestl(fn,parts,bed=180): t=trimesh.util.concatenate([tm(v) for v in parts]); t.apply_translation([bed/2-t.bounds[:,0].mean(),bed/2-t.bounds[:,1].mean(),-t.bounds[0,2]]); t.export(fn); return t
# ---- Dummy 13 wrist: the hand is cut off and replaced by a 6 mm ball
ZC=83.5; ARM=(lambda A:np.c_[np.diag([1,-1,1])@A[:,:3]@np.diag([1,-1,1]),np.diag([1,-1,1])@A[:,3]])(R3(Rh(AO),J['shoulder']['c'])); ARMI=inv(ARM)
def dummy(P):
    P=dict(P); q=P['forearm_r'].transform(ARMI); zf=ZC+D13.NECK_L; s=q.slice(zf+.1).bounds(); cx=(s[0]+s[2])/2; box=lambda x0,x1,h0,h1,z0,z1:M.cube((x1-x0,h1-h0,z1-z0)).translate((x0,-h1,z0))
    q=max(q.trim_by_plane((0,0,1),zf).decompose(),key=lambda a:a.volume())+box(cx-D13.NECK_W/2,cx+D13.NECK_W/2,*D13.NECK_H,ZC,zf+.6)+M.sphere(D13.BALL/2,96).translate((cx,-D13.CENTRE_H,ZC)).trim_by_plane((0,-1,0),0)
    q=q.transform(ARM); P['forearm_r']=q; P['forearm_l']=q.mirror((1,0,0)); print('dummy13 wrist: face',np.round(s,1).tolist(),'ball x',round(cx,2)); return P,cx
# ---- stand: a plate with a shallow bed for each foot
def stand(P,clear=.35,deep=1.6,t=3.2):
    a=SOLE; cs=m3.CrossSection()
    for k in('foot_r','foot_l'):
        q=P[k].rotate((a,0,0)); z=q.bounding_box()[2]
        for d in(.05,.5,1.,1.6): cs+=q.slice(z+d)
    b=cs.bounds(); c=((b[0]+b[2])/2,(b[1]+b[3])/2); plate=M.extrude(m3.CrossSection.square((b[2]-b[0]+16-10,b[3]-b[1]+22-10),True).offset(5,m3.JoinType.Round,2,96).translate(c),t,scale_top=(1,1))
    return plate-M.extrude(cs.offset(clear,m3.JoinType.Round,2,48),deep+.1).translate((0,0,t-deep)),a
# ---- five clearances on one plate: dots on the chest tell them apart
def dots(t,n): # dimples in the chest
    for i in range(n):
        x=(i-(n-1)/2)*3.2; top=-max(-p for c in (t^M.cube((.1,60,.1)).translate((x-.05,-60,119.95))).to_mesh().vert_properties[:,1:2] for p in c); t=t-M.sphere(1.1,32).translate((x,top-.35,120.))
    return t
def arrange(P,gap=3.,bed=252.,S=1.):
    """figures alternately head up / head down; the closest pitch at which the outlines stay `gap` apart"""
    u=M.batch_boolean([lay(v) for v in P.values()],m3.OpType.Add).project(); b=u.bounds(); u=u.translate((-(b[0]+b[2])/2,-(b[1]+b[3])/2)); d=u.rotate(180); best=None; ug=u.offset(gap,m3.JoinType.Round,2,24); hit=lambda A,x,y,B:(A^B.translate((x,y))).area()>.01
    H=b[3]-b[1]; wid=b[2]-b[0]
    for y in np.arange(0,bed-H+.01,4.):
        x=10.
        while hit(ug,x,y,d): x+=1.
        x2=max(10.,0); dg=d.offset(gap,m3.JoinType.Round,2,24)
        while hit(dg,x2,-y,u) or hit(ug,x+x2,0,u): x2+=1.
        w=2*(x+x2)+wid
        if best is None or w<best[0]: best=(w,x,x2,y)
    print('plate: width %.0f, steps %.0f / %.0f, offset %.0f, height %.0f'%(*best,H+best[3])); return best,(b[0]+b[2])/2,(b[1]+b[3])/2,wid,H
def plate(names):
    Fs=[figure(n) for n in names]; (w,x1,x2,y),cx,cy,wid,H=arrange(Fs[0]); out=[]; X=0
    for i,F in enumerate(Fs):
        F=dict(F); F['torso']=dots(F['torso'],i+1); up=i%2==0
        for v in F.values(): v=lay(v).translate((-cx,-cy,0)); v=v if up else v.rotate((0,0,180)).translate((0,y,0)); out.append(v.translate((X,0,0)))
        X+=x1 if up else x2
    return out,len(Fs[0])
if __name__=='__main__':
    what=sys.argv[1:] or ['figure','plate']; T=WORK+'robot/'; os.makedirs(T,exist_ok=True)
    if 'figure' in what:
        P=figure('fig'); assert volume_ok(P.values()); a=[(k,lay(v)) for k,v in P.items()]; write3mf(ROOT+'variants/articulated_clean_no_sockets.3mf','figure',a); t=writestl(T+'3_robot_normal.stl',[v for _,v in a]); print('figure',t.extents.round(1).tolist(),'bodies',len(a),'g',round(sum(v.volume() for v in P.values())*1.24e-3,1))
        Q,cx=dummy(P); assert volume_ok(Q.values()); a=[(k,lay(v)) for k,v in Q.items()]; write3mf(ROOT+'dummy13/d13_figure.3mf','figure_d13',a); writestl(T+'4_robot_dummy13.stl',[v for _,v in a])
        s,ang=stand(P); assert volume_ok([s]); writestl(T+'6_stand_feet.stl',[s]); z=lambda p:min(p[k].rotate((ang,0,0)).bounding_box()[2] for k in('foot_r','foot_l')); mv=(0,0,3.2-1.6-z(P)+.01); print('stand',np.round(np.array(s.bounding_box())[3:]-np.array(s.bounding_box())[:3],1).tolist(),'overlap with the standing figure',round(sum((v.rotate((ang,0,0)).translate(mv)^s).volume() for v in P.values()),3)); tm(s).export(WORK+'stand.stl')
        from build13 import open_hand,fist                                  # the hands that go on the ball: do they clear the thigh?
        for n,h in(('open',open_hand(1)),('fist',fist(1))): h=h.translate((cx,0,ZC)).transform(ARM); print('d13 hand',n,'overlap as printed:',{k:round((h^Q[k]).volume(),2) for k in('thigh_r','pelvis','torso','forearm_r')})
    if 'plate' in what:
        out,n=plate(['g20','g25','fig','g35','g40']); assert volume_ok(out); t=writestl(WORK+'robot_clearance_5.stl',out,256); print('plate',t.extents.round(1).tolist(),'bodies',len(out)); g=min(out[i].min_gap(out[j],9) for i in range(len(out)) for j in range(i+1,len(out)) if i//n!=j//n); print('closest two figures %.2f mm'%g)
        with zipfile.ZipFile(ROOT+'print/robot_clearance_5.zip','w',zipfile.ZIP_DEFLATED,compresslevel=9) as z: z.write(WORK+'robot_clearance_5.stl','robot_clearance_5.stl')

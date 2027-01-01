"""everything that is shipped: the figure (STL, 3MF), the Dummy 13 wrist version, the foot stand, the plate with five clearances"""
import sys,os,math,json,zipfile,shutil,numpy as np,trimesh,manifold3d as m3; import common
from common import W as WORK; from see import load,pose; from check import man; from spec import *; from mk import M,R3,Rh,inv
ROOT=os.path.normpath(os.path.join(common.HERE,'..','..'))+'/'
sys.path.append(ROOT+'dummy13'); import params as D13
tm=lambda m:(lambda e:trimesh.Trimesh(np.asarray(e.vert_properties)[:,:3],np.asarray(e.tri_verts),process=False))(m.to_mesh())
lay=lambda m:m.rotate((-90,0,0))                     # figure axes (x,-h,z) -> lying on the bed (x,z,h)
EAR_GAP=.7
def ears(P,foot=4.5):
    """one-layer tabs that keep the feet on the bed while printing; cut off afterwards"""
    Q=dict(P); P=dict(P); t=.2
    for s,m in(('r',1),('l',-1)):
        for k in('foot_'+s,):
            if k not in P: continue
            q=P[k]; c=lay(q).slice(.1); b=c.bounds()
            e=m3.CrossSection.square((b[2]-b[0]+5,foot+1.2)).translate((b[0]-2.5,b[1]-foot)); e=e.offset(-1.2,m3.JoinType.Round,2,32).offset(1.2,m3.JoinType.Round,2,32)
            for o,v in Q.items():      # stay clear of every other part, all through the tab and the layers just above it
                if o!=k:
                    for h in(.02,.1,.2,.35,.5): e=e-lay(v).slice(h).offset(EAR_GAP,m3.JoinType.Round,2,32)
            e=max(e.decompose(),key=lambda a:(a^c).area()); P[k]=q+M.extrude(e,t).rotate((90,0,0))
    return P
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
     '3D/3dmodel.model':H+'<model unit="millimeter" xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02"><resources><basematerials id="1"><base name="PLA" displaycolor="#e8e2d6"/></basematerials>'+f'<object id="2" name="{name}" type="model" pid="1" pindex="0"><mesh><vertices>'+''.join('<vertex x="%.6f" y="%.6f" z="%.6f"/>'%tuple(p) for p in V)+'</vertices><triangles>'+''.join('<triangle v1="%d" v2="%d" v3="%d"/>'%tuple(f) for f in F)+'</triangles></mesh></object></resources><build><item objectid="2"/></build></model>',
     'Metadata/model_settings.config':H+f'<config><object id="2"><metadata key="name" value="{name}"/>'+''.join(f'<metadata key="{a}" value="{b}"/>' for a,b in B.items())+f'<part id="2" subtype="normal_part"><metadata key="name" value="{name}"/></part></object></config>',
     'Metadata/Slic3r_PE_model.config':H+f'<config><object id="2"><metadata type="object" key="name" value="{name}"/>'+''.join(f'<metadata type="object" key="{a}" value="{b}"/>' for a,b in P.items())+''.join(f'<volume firstid="{a}" lastid="{b}"><metadata type="volume" key="name" value="{pn}"/></volume>' for pn,a,b in vol)+'</object></config>'}
    with zipfile.ZipFile(fn,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z: [z.writestr(k,v) for k,v in Z.items()]
def writestl(fn,parts,bed=180): t=trimesh.util.concatenate([tm(v) for v in parts]); t.apply_translation([bed/2-t.bounds[:,0].mean(),bed/2-t.bounds[:,1].mean(),-t.bounds[0,2]]); t.export(fn); return t
# ---- Dummy 13 wrist: the hand is cut off and replaced by a 6 mm ball
ZC=83.5; ARM=(lambda A:np.c_[np.diag([1,-1,1])@A[:,:3]@np.diag([1,-1,1]),np.diag([1,-1,1])@A[:,3]])(R3(Rh(AO),J['shoulder']['c'])); ARMI=inv(ARM)
def dummy(P):
    P=dict(P); q=P['forearm_r'].transform(ARMI); zf=ZC+D13.NECK_L; s=q.slice(zf+.1).bounds(); cx=(s[0]+s[2])/2; box=lambda x0,x1,h0,h1,z0,z1:M.cube((x1-x0,h1-h0,z1-z0)).translate((x0,-h1,z0))
    q=max(q.trim_by_plane((0,0,1),zf).decompose(),key=lambda a:a.volume())+box(cx-D13.NECK_W/2,cx+D13.NECK_W/2,*D13.NECK_H,ZC,zf+.6)+M.sphere(D13.BALL/2,96).translate((cx,-D13.CENTRE_H,ZC)).trim_by_plane((0,-1,0),0)
    q=q.transform(ARM); P['forearm_r']=q; P['forearm_l']=q.mirror((1,0,0)); P.pop('hand_r'); P.pop('hand_l'); print('dummy13 wrist: face',np.round(s,1).tolist(),'ball x',round(cx,2)); return P,cx
# ---- stand: a plate with a shallow bed for each foot
def stand(P,clear=.35,deep=1.6,t=3.2):
    a=SOLE; cs=m3.CrossSection()
    for k in('foot_r','foot_l','shin_r','shin_l'):
        q=P[k].rotate((a,0,0)); z=P['foot_r'].rotate((a,0,0)).bounding_box()[2]
        for d in(.05,.4,.8,1.2,1.6): cs+=q.slice(z+d)
    b=cs.bounds(); c=((b[0]+b[2])/2,(b[1]+b[3])/2); plate=M.extrude(m3.CrossSection.square((b[2]-b[0]+16-10,b[3]-b[1]+22-10),True).offset(5,m3.JoinType.Round,2,96).translate(c),t,scale_top=(1,1))
    return plate-M.extrude(cs.offset(clear,m3.JoinType.Round,2,48),deep+.1).translate((0,0,t-deep)),a
# ---- five clearances on one plate: dots on the chest tell them apart
def dots(t,n): # dimples in the chest
    for i in range(n):
        x=(i-(n-1)/2)*3.2; top=-max(-p for c in (t^M.cube((.1,60,.1)).translate((x-.05,-60,119.95))).to_mesh().vert_properties[:,1:2] for p in c); t=t-M.sphere(1.1,32).translate((x,top-.35,120.))
    return t
def plate(names):
    """places from plate5b.json (pack5.py, then pack5b.py): x, y, turn of each figure"""
    L=json.load(open(common.HERE+'/plate5b.json')); out=[]
    for i,(n,(x,y,a)) in enumerate(zip(names,L['place'])):
        F=figure(n); u=[lay(v) for v in F.values()]; b=np.array([v.bounding_box() for v in u]); c=(b[:,:3].min(0)+b[:,3:].max(0))/2; F['torso']=dots(F['torso'],i+1); out+=[lay(v).translate((-c[0],-c[1],0)).rotate((0,0,a)).translate((x,y,0)) for v in F.values()]
    return out,len(F)
if __name__=='__main__':
    what=sys.argv[1:] or ['figure','plate']; T=WORK+'robot/'; os.makedirs(T,exist_ok=True)
    if 'figure' in what:
        P=figure('fig'); assert volume_ok(P.values()); a=[(k,lay(v)) for k,v in ears(P).items()]; write3mf(ROOT+'variants/articulated_clean_no_sockets.3mf','figure',a); t=writestl(T+'3_robot_normal.stl',[v for _,v in a]); print('figure',t.extents.round(1).tolist(),'bodies',len(a),'g',round(sum(v.volume() for v in P.values())*1.24e-3,1))
        Q,cx=dummy(P); assert volume_ok(Q.values()); a=[(k,lay(v)) for k,v in ears(Q).items()]; write3mf(ROOT+'dummy13/d13_figure.3mf','figure_d13',a); writestl(T+'4_robot_dummy13.stl',[v for _,v in a])
        s,ang=stand(P); assert volume_ok([s]); writestl(T+'6_stand_feet.stl',[s]); z=lambda p:min(p[k].rotate((ang,0,0)).bounding_box()[2] for k in('foot_r','foot_l')); mv=(0,0,3.2-1.6-z(P)+.01); print('stand',np.round(np.array(s.bounding_box())[3:]-np.array(s.bounding_box())[:3],1).tolist(),'overlap with the standing figure',round(sum((v.rotate((ang,0,0)).translate(mv)^s).volume() for v in P.values()),3)); tm(s).export(WORK+'stand.stl')
        from build13 import open_hand,fist                                  # the hands that go on the ball: do they clear the thigh?
        for n,h in(('open',open_hand(1)),('fist',fist(1))): h=h.translate((cx,0,ZC)).transform(ARM); print('d13 hand',n,'overlap as printed:',{k:round((h^Q[k]).volume(),2) for k in('thigh_r','pelvis','torso','forearm_r')})
    if 'plate' in what:
        out,n=plate(['g20','g25','fig','g35','g40']); assert volume_ok(out); t=writestl(WORK+'robot_clearance_5.stl',out,256); print('plate',t.extents.round(1).tolist(),'bodies',len(out)); g=min(out[i].min_gap(out[j],9) for i in range(len(out)) for j in range(i+1,len(out)) if i//n!=j//n); print('closest two figures %.2f mm'%g)
        with zipfile.ZipFile(ROOT+'print/robot_clearance_5.zip','w',zipfile.ZIP_DEFLATED,compresslevel=9) as z: z.write(WORK+'robot_clearance_5.stl','robot_clearance_5.stl')
    if 'zip' in what:
        # elbow test: the real elbows of the five clearances, cut out of the figures
        zc=J['elbow']['c'][2]; big=lambda q:max(q.decompose(),key=lambda a:a.volume())
        def mark(up,n,z0):      # n dimples on the upper arm
            b=up.slice(z0-1.).bounds(); xm=(b[0]+b[2])/2
            for k in range(n): x=xm+(k%3-1)*2.1; z=z0-2.1*(k//3); c=(up^M.cube((.2,40,.2)).translate((x-.1,-40,z-.1))).bounding_box(); up=up-M.sphere(.8,24).translate((x,c[1]-.15,z))
            return up
        out=[]
        for i,n in enumerate(('g20','g25','fig','g35','g40')):
            F=figure(n); up=big(F['upper_arm_r'].transform(ARMI).trim_by_plane((0,0,-1),-(zc+13.))); fo=big(F['forearm_r'].transform(ARMI).trim_by_plane((0,0,1),zc-16.)); out+=[lay(v).translate((i*13.,0,0)) for v in(mark(up,i+1,zc+10.8),fo)]
        assert volume_ok(out); t=writestl(T+'1_test_elbow.stl',out); shutil.copy(T+'1_test_elbow.stl',ROOT+'print/elbow_clearance_5.stl'); print('elbow test',t.extents.round(1).tolist(),'bodies',len(out),'gaps',[round(out[2*i].min_gap(out[2*i+1],2),3) for i in range(5)])
        # hold test: whole arms with a piece of the chest as a handle, gap 0.30, grip 0.05 / 0.10 / 0.15 / 0.20
        out=[]; c=J['shoulder']['c']
        for i,n in enumerate(('b05','fig','b15','b20')):
            F=ears(figure(n)); h=F['torso']^M.cube((11.,40.,17.)).translate((4.,-40.,c[2]-8.5)); h=big(h); A=[h,mark(F['upper_arm_r'].transform(ARMI),i+1,zc+10.8).transform(ARM),F['forearm_r'],F['hand_r']]; out+=[lay(v).translate((i*31.,0,0)) for v in A]
        assert volume_ok(out); t=writestl(T+'1b_test_hold.stl',out); print('hold test',t.extents.round(1).tolist(),'bodies',len(out),'closest arms',round(min(out[a].min_gap(out[b],9) for a in range(len(out)) for b in range(a) if a//4!=b//4),2))
        Z=ROOT+'print/robot_all.zip'; old=zipfile.ZipFile(Z); keep={n:old.read(n) for n in old.namelist() if n.endswith(('2_test_dummy13_fit.stl','5_dummy13_hands_adapters.stl'))}; old.close(); assert len(keep)==2
        with zipfile.ZipFile(Z,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
            z.write(common.HERE+'/settings_note.txt','robot/読んで_設定.txt'); [z.writestr(n,v) for n,v in keep.items()]; [z.write(T+f,'robot/'+f) for f in('1_test_elbow.stl','1b_test_hold.stl','3_robot_normal.stl','4_robot_dummy13.stl','6_stand_feet.stl')]
        print(zipfile.ZipFile(Z).namelist())

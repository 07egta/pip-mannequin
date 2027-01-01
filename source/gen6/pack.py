"""write the print plates (3MF with settings baked in) and the accessory files"""
import sys,os,json,math,zipfile,numpy as np,trimesh,manifold3d as m3
sys.path[:0]=['/home/claude/mh','/home/claude/cad-9f56/gen6']; import conn
from tools import load,man
M=m3.Manifold; R='/home/claude/cad-9f56/'; OUT=R+'addons/'; os.makedirs(OUT,exist_ok=True)
def tm(m): me=m.to_mesh(); return trimesh.Trimesh(np.asarray(me.vert_properties)[:,:3],np.asarray(me.tri_verts),process=False)
def man_t(t): return M(m3.Mesh(t.vertices.astype(np.float32),t.faces.astype(np.uint32)))
def down(m): b=m.bounding_box(); return m.translate((0,0,-b[2]))
def at(m,x,y): b=m.bounding_box(); return m.translate((x-b[0],y-b[1],-b[2]))
def onback(m): return m.rotate((-90,0,0))   # the figure's flat back (y=0) goes on the bed
def write(fn,objs):
    """objs: list of (name,[(part name,manifold)]) already placed"""
    lo=np.min([v.bounding_box()[:3] for _,vs in objs for _,v in vs],0); hi=np.max([v.bounding_box()[3:] for _,vs in objs for _,v in vs],0)
    off=np.array([(180-(hi[0]-lo[0]))/2-lo[0],(180-(hi[1]-lo[1]))/2-lo[1],-lo[2]]); assert max(hi[:2]-lo[:2])<=176,(fn,hi-lo)
    res=['<basematerials id="1"><base name="PLA" displaycolor="#e8e2d6"/></basematerials>']; items=[]; ms=[]; ps=[]; lr=[]
    B=dict(wall_loops='6',sparse_infill_density='100%',sparse_infill_pattern='zig-zag',layer_height='0.16',enable_support='0',brim_type='no_brim',elefant_foot_compensation='0.15')
    P=dict(perimeters='6',fill_density='100%',fill_pattern='rectilinear',layer_height='0.16',support_material='0',brim_width='0',elefant_foot_compensation='0.15')
    for k,(nm,vs) in enumerate(objs):
        oid=k+2; V=[]; F=[]; n=0; ranges=[]
        for pn,v in vs:
            t=tm(v.translate(tuple(off))); ranges.append((pn,len(F),len(F)+len(t.faces)-1)); F+=list(t.faces+n); V+=list(t.vertices); n+=len(t.vertices)
        mesh='<mesh><vertices>'+''.join('<vertex x="%.5f" y="%.5f" z="%.5f"/>'%tuple(p) for p in V)+'</vertices><triangles>'+''.join('<triangle v1="%d" v2="%d" v3="%d"/>'%tuple(f) for f in F)+'</triangles></mesh>'
        res.append(f'<object id="{oid}" name="{nm}" type="model" pid="1" pindex="0">{mesh}</object>'); items.append(f'<item objectid="{oid}"/>')
        md=lambda d,extra='': ''.join(f'<metadata {extra}key="{a}" value="{b}"/>' for a,b in d.items())
        ms.append(f'<object id="{oid}"><metadata key="name" value="{nm}"/>{md(B)}<part id="{oid}" subtype="normal_part"><metadata key="name" value="{nm}"/></part></object>')
        ps.append(f'<object id="{oid}"><metadata type="object" key="name" value="{nm}"/>{md(P,"type=\"object\" ")}'+''.join(f'<volume firstid="{a}" lastid="{b}"><metadata type="volume" key="name" value="{pn}"/></volume>' for pn,a,b in ranges)+'</object>')
        lr.append(f'<object id="{k+1}"><range min_z="0" max_z="175"><option opt_key="extruder">0</option><option opt_key="wall_loops">6</option><option opt_key="sparse_infill_density">100%</option><option opt_key="layer_height">0.16</option></range></object>')
    src=zipfile.ZipFile(R+'robo_pip.3mf'); H='<?xml version="1.0" encoding="UTF-8"?>'
    F={n:src.read(n) for n in ('[Content_Types].xml','_rels/.rels') if n in src.namelist()}
    for n in src.namelist():
        if n.endswith('.rels') or 'Content_Types' in n: F[n]=src.read(n)
    F['3D/3dmodel.model']=H+'<model unit="millimeter" xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02"><resources>'+''.join(res)+'</resources><build>'+''.join(items)+'</build></model>'
    F['Metadata/model_settings.config']=H+'<config>'+''.join(ms)+'</config>'
    F['Metadata/Slic3r_PE_model.config']=H+'<config>'+''.join(ps)+'</config>'
    F['Metadata/layer_config_ranges.xml']=H+'<objects>'+''.join(lr)+'</objects>'
    with zipfile.ZipFile(fn,'w',zipfile.ZIP_DEFLATED) as z:
        for n,s in F.items(): z.writestr(n,s)
    allm=trimesh.util.concatenate([tm(v) for _,vs in objs for _,v in vs]); allm.export(R+'work/'+os.path.basename(fn)[:-4]+'_chk.stl')
    sh=[v for _,vs in objs for _,v in vs]; print(os.path.basename(fn),'parts',len(sh),'watertight',all(tm(v).is_watertight for v in sh),'size',allm.extents.round(1).tolist(),'g',round(sum(v.volume() for v in sh)*1.24e-3,1))
def lying_pin(af,length=conn.PINLEN): return down(conn.pin(af,length).rotate((0,90,0)))
def sk(n): return man_t(trimesh.load(R+f'skins/{n}.stl'))
# ---- figure plate
fig=trimesh.load(R+'work/fig.stl'); sh=[s for s in fig.split(only_watertight=False) if abs(s.volume)>5]
figm=[(f'body{i+1}',onback(man_t(s))) for i,s in enumerate(sorted(sh,key=lambda s:-s.volume))]
bb=np.array([v.bounding_box() for _,v in figm]); x1=bb[:,3].max(); y0=bb[:,1].min()
pins=[('pin_%d'%i,at(lying_pin(conn.PIN),x1+4,y0+12+i*7)) for i in range(4)]
write(R+'robo_pip.3mf',[('KASANE figure',figm)]+[(n,[(n,v)]) for n,v in pins])
# ---- add-ons plate
hands=[]
for n in ('hand_open','hand_fist'):
    r=onback(sk(n)); hands+=[(n+'_R',r),(n+'_L',r.mirror((1,0,0)))]
objs=[(n,[(n,at(v,i*14,0))]) for i,(n,v) in enumerate(hands)]
# stand: disc with slot + post printed on its side, post leaning like the figure's flat back
a=math.radians(json.load(open('/home/claude/mh/joints_cfg.json'))['sole']); zs=conn.BACK_Z*math.cos(a); ys=-conn.BACK_Z*math.sin(a); W,T=7.0,5.0
top=zs+4.5; t=math.tan(a); d=T/math.cos(a)
poly=[(0,-3),(d,-3),(d,0),(d-top*t,top),(-top*t,top),(0,0)]     # (y,z)
post=M.extrude(m3.CrossSection([poly]),W).rotate((90,0,0)).rotate((0,0,90)).translate((-W/2,0,0))
bb_=post.bounding_box(); assert abs(bb_[1]+top*t)<.05 and abs(bb_[5]-top)<.05,bb_
hole=conn.socket((0,0,0),'+z').rotate((-90,0,0)).rotate((-180,0,0)) if False else M.extrude(conn.octa(conn.SOCKET),conn.DEPTH+.05).translate((0,0,-.05)).rotate((-90,0,0)).rotate((math.degrees(a),0,0))
post-=hole.translate((0,ys,zs))
base=M.cylinder(3,28,28,128).translate((0,-9,-3))-M.cube((W+.2,d+.2,5)).translate((-(W+.2)/2,-.1,-4))
objs+=[('stand_base',[('stand_base',at(base,60,0))]),('stand_post',[('stand_post',at(down(post.rotate((0,90,0))),0,62))])]
blank=M.cube((16,12,6))-conn.socket((8,6,6),'-z')
objs+=[('blank_adapter',[('blank_adapter',at(blank,0,30))])]+[('pin_%d'%i,[('pin_%d'%i,at(lying_pin(conn.PIN),22+i*11,30+0))]) for i in range(5)]
write(OUT+'kasane_addons.3mf',objs)
for n,v in (('pin_3.00',lying_pin(conn.PIN)),('blank_adapter',blank),('stand_base',down(base)),('stand_post',down(post.rotate((0,90,0)))),('hand_open_R',onback(sk('hand_open'))),('hand_fist_R',onback(sk('hand_fist')))): tm(down(v)).export(OUT+n+'.stl')
# ---- fit test: two-socket block, three pin sizes left to right
block=M.cube((12,10,8))-conn.socket((6,5,8),'-z')-conn.socket((6,0,4),'-y').mirror((0,1,0))
objs=[('socket_block',[('socket_block',at(block,0,0))])]
for i,(af,) in enumerate(((2.9,),(3.0,),(3.1,))):
    p=at(lying_pin(af),18,i*7); objs.append((f'pin_{af:.2f}',[(f'pin_{af:.2f}',p)]))
    for k in range(i+1): objs.append((f'mark{i}{k}',[(f'mark{i}{k}',at(M.cylinder(.8,1,1,24),28.5+k*3,i*7))]))
write(R+'fit_test_pins.3mf',objs)
# ---- assembled stand check (figure upright on the disc)
F=man_t(fig).rotate((math.degrees(a),0,0)); F=F.translate((0,0,-F.bounding_box()[2]))
print('post vs figure overlap mm3',round((F^post).volume(),2),'base vs figure',round((F^base).volume(),2))

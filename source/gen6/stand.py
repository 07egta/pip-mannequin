"""display stands. (1) no-socket figure: post + snap ring around the lower chest. (2) socket figure: post into the back socket."""
exec(open('/home/claude/cad-9f56/gen6/pack.py').read().split('# ---- figure plate')[0])
CS=m3.CrossSection
a=math.radians(json.load(open('/home/claude/mh/joints_cfg.json'))['sole']); t=math.tan(a); W,T=7.0,5.0; d=T/math.cos(a)
TAB=4.6; ZCLIP=110.6
def post(h,off):     # leaning post, front face 'off' mm behind the figure's back, hole for a pin at height h along the back
    zs=h*math.cos(a); ys=-h*math.sin(a)+off; top=zs+4.5
    poly=[(off,-3),(off+d,-3),(off+d,0),(off+d-top*t,top),(off-top*t,top),(off,0)]
    p=M.extrude(m3.CrossSection([poly]),W).rotate((90,0,0)).rotate((0,0,90)).translate((-W/2,0,0))
    hole=M.extrude(conn.octa(conn.SOCKET),conn.DEPTH+.05).translate((0,0,-.05)).rotate((-90,0,0)).rotate((math.degrees(a),0,0)).translate((0,ys,zs))
    return p-hole
def base(off): return M.cylinder(3,28,28,128).translate((0,-9,-3))-M.cube((W+.2,d+.2,5)).translate((-(W+.2)/2,off-.1,-4))
def upright(m): return m.rotate((math.degrees(a),0,0))
F=man_t(trimesh.load(R+'work/plain.stl')); F=upright(F); dz=-F.bounding_box()[2]; F=F.translate((0,0,dz))
zc=ZCLIP*math.cos(a)
torso=max(F.decompose(),key=lambda m:0)
parts=F.decompose()
def near(m):
    b=m.bounding_box(); return b[0]<-9 and b[3]>9 and b[2]<zc<b[5] and b[5]>140
tor=[m for m in parts if near(m)]; assert len(tor)==1
sec=CS()
for k in np.linspace(-2.5,2.5,6): sec=sec+tor[0].slice(zc+k-dz*0)
sec=CS.hull(sec)
inner=sec.offset(.2,m3.JoinType.Round); outer=sec.offset(1.4,m3.JoinType.Round)
pts=np.concatenate(sec.to_polygons()); w=np.abs(pts[:,0]).max(); ywide=pts[np.abs(pts[:,0])>w-.05][:,1].mean(); yfront=pts[:,1].min()
def halfw(y): return (sec^CS.square((60,.1)).translate((-30,y))).bounds()[2]
cut=ywide
while cut>yfront+.3 and w-halfw(cut)<.6: cut-=.2
ring=(outer-inner)-CS.square((60,40)).translate((-30,cut-40))
xf=halfw(cut)
back=sec.bounds()[3]-t*0
tab=M.cube((8,TAB-.2,5)).translate((-4,back+.2,zc-2.5))
clip=M.extrude(ring,5).translate((0,0,zc-2.5))+tab
h_sock=zc   # world height of the pin
sock=M.extrude(conn.octa(conn.SOCKET),conn.DEPTH+.05).translate((0,0,-.05)).rotate((90,0,0)).translate((0,back+TAB+.01,zc))
clip-=sock
# post behind the tab: pin axis level
off=back+TAB+.3+zc*t
def post_level(h,off):
    top=h+4.5
    poly=[(off,-3),(off+d,-3),(off+d,0),(off+d-top*t,top),(off-top*t,top),(off,0)]
    p=M.extrude(m3.CrossSection([poly]),W).rotate((90,0,0)).rotate((0,0,90)).translate((-W/2,0,0))
    hole=M.extrude(conn.octa(conn.SOCKET),conn.DEPTH+.05).translate((0,0,-.05)).rotate((-90,0,0)).translate((0,off-h*t,h))
    return p-hole
p1=post_level(zc,off); b1=base(off)
def overlap(x): return round((F^x).volume(),3)
print('section half width',round(w,2),'opening half width',round(xf,2),'snap per side',round(w-xf,2))
for m in parts:
    v=m^clip
    if v.volume()>.05: bb=v.bounding_box(); print(' clip touches part',[round(q,1) for q in m.bounding_box()],'at',[round(q,1) for q in bb],round(v.volume(),2))
print('overlap mm3 clip',overlap(clip),'post',overlap(p1),'base',overlap(b1),'post^clip',round((p1^clip).volume(),3))
assert len(clip.decompose())==1
def side(m): return down(m.rotate((0,90,0)))
for nm,v in (('stand_waist_base',down(b1)),('stand_waist_post',side(p1)),('stand_waist_clip',down(clip)),('pin_3.00',lying_pin(conn.PIN))):
    tm(down(v)).export(R+f'addons/{nm}.stl')
write(R+'addons/stand_waist.3mf',[(n,[(n,at(v,x,y))]) for n,v,x,y in (('base',down(b1),0,0),('post',side(p1),0,62),('ring',down(clip),62,0),('pin',lying_pin(conn.PIN),62,34),('pin_spare',lying_pin(conn.PIN),74,34))])
# socket stand (version 2)
p2=post(conn.BACK_Z,.15); b2=base(.15)
F2=man_t(trimesh.load(R+'dummy13/work/fig.stl')) if os.path.exists(R+'dummy13/work/fig.stl') else None
if F2 is not None:
    F2=upright(F2); F2=F2.translate((0,0,-F2.bounding_box()[2])); v=F2^p2; print('  where',[round(q,2) for q in v.bounding_box()]); print('socket stand overlap post',round((F2^p2).volume(),3),'base',round((F2^b2).volume(),3))
for nm,v in (('stand_base',down(b2)),('stand_post',side(p2))): tm(down(v)).export(R+f'addons/{nm}.stl')
write(R+'addons/stand_socket.3mf',[(n,[(n,at(v,x,y))]) for n,v,x,y in (('base',down(b2),0,0),('post',side(p2),0,62),('pin',lying_pin(conn.PIN),62,0),('pin_spare',lying_pin(conn.PIN),74,0))])
# picture
def body_(m):
    q=tm(m); P=q.vertices[q.faces].reshape(-1,3); n=np.repeat(q.face_normals,3,axis=0); return dict(p=P,i=np.arange(len(P)).reshape(-1,3),n=n,vol=m.volume())
from tools import render
S={'f':body_(F),'c':body_(clip),'p':body_(p1),'b':body_(b1)}
render(S,{k:np.eye(4) for k in S},[(0,6,(0,0,78),185),(65,10,(0,0,78),185),(150,15,(0,0,78),185)],W=420,H=800,out=R+'work/stand.png')

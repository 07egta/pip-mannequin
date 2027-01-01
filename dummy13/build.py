import sys,math,json,shutil,os
R='/home/claude/cad-9f56/'; D=R+'dummy13/'; sys.path[:0]=[D,'/home/claude/mh',R+'gen6']
import numpy as np,trimesh,manifold3d as m3,conn
from params import *
M=m3.Manifold; CS=m3.CrossSection
exec(open(R+'gen6/pack.py').read().split('# ---- figure plate')[0].replace("import conn\n","conn\n",1)) if False else None
exec(open(R+'gen6/pack.py').read().split('# ---- figure plate')[0])
def box(x0,x1,h0,h1,z0,z1): return M.cube((x1-x0,h1-h0,z1-z0)).translate((x0,-h1,z0))   # h = height above bed = -y
def ball(x,z,d=BALL): return M.sphere(d/2,96).translate((x,-CENTRE_H,z)).trim_by_plane((0,-1,0),0)
def ring(x,z,socket=SOCKET):
    """C socket, centre (x,CENTRE_H,z), mouth toward +z"""
    r=socket/2; k=r/(SOCKET/2); T=RING_H/2; y=1.85; a=math.asin(y/r)
    pts=[(CHAMFER_R*k,-T),(RING_OD/2-.5,-T),(RING_OD/2,-T+.5),(RING_OD/2,T-.5),(RING_OD/2-.5,T),(CHAMFER_R*k,T)]
    pts+=[(r*math.cos(t),r*math.sin(t)) for t in np.linspace(a,-a,40)]
    s=CS([pts]).revolve(96).rotate((90,0,0))                       # axis now along y
    u,w=TIP[0]*k,TIP[1]*k
    cut=CS([[(0,0),(u,w),(LIP[0],LIP[1]),(LIP[0]+.2,7),(-LIP[0]-.2,7),(-LIP[0],LIP[1]),(-u,w)]]).extrude(8).translate((0,0,-4)).rotate((90,0,0))
    return (s-cut).translate((x,-CENTRE_H,z))
def cap(p,q,rp,rq=None):   # capsule between (x,h,z) points
    a=M.sphere(rp,48).translate((p[0],-p[1],p[2])); b=M.sphere(rq or rp,48).translate((q[0],-q[1],q[2])); return M.batch_hull([a,b])
def open_hand(side=1,socket=SOCKET):     # side=1: thumb toward -x
    f=M.batch_hull([M.sphere(1.5,48).translate((x,-1.5,z)) for x,z in((-2.0,-4.6),(2.0,-4.6),(-2.6,-8.6),(2.6,-8.6))])
    for dx,L in((-2.25,5.0),(-.75,6.0),(.75,6.3),(2.25,5.4)): f+=cap((dx,.95,-8.8),(dx*1.14,.95,-8.8-L),.88,.75)
    f+=cap((-2.2,1.3,-5.4),(-4.9,1.1,-9.6),1.15,.85)
    bore=M.sphere(socket/2+.05,64).translate((0,-CENTRE_H,0))
    h=ring(0,0,socket)+(f.trim_by_plane((0,-1,0),0)-bore)
    return h if side>0 else h.mirror((1,0,0))
def fist(side=1,socket=SOCKET):
    f=M.batch_hull([M.sphere(1.4,48).translate((x,-h,z)) for x in(-2.4,2.4) for h in(1.4,3.6) for z in(-4.7,-9.6)])
    for dx in(-1.35,0,1.35): f-=cap((dx,5.3,-7.6),(dx,4.6,-11.6),.35)
    f+=cap((-2.9,2.4,-5.6),(-1.0,4.4,-8.0),1.1)
    bore=M.sphere(socket/2+.05,64).translate((0,-CENTRE_H,0))
    h=ring(0,0,socket)+(f.trim_by_plane((0,-1,0),0)-bore)
    return h if side>0 else h.mirror((1,0,0))
def neck_down(x,zc):    # neck + ball hanging under a shoulder face at zc+NECK_L
    return box(x-NECK_W/2,x+NECK_W/2,NECK_H[0],NECK_H[1],zc,zc+NECK_L+.6)+ball(x,zc)
# ---- body parts
os.makedirs(D+'skins',exist_ok=True)
for f in os.listdir(R+'skins_plain'):
    if f.endswith('.stl'): shutil.copy(R+'skins_plain/'+f,D+'skins/'+f)
def one(t): return max(t.decompose(),key=lambda a:a.volume())
def load_(n): t=trimesh.load(D+f'skins/{n}.stl'); return man_t(t)
fa=load_('forearm'); zf=conn.ZC+NECK_L
s=fa.slice(zf+.1).bounds(); cx=(s[0]+s[2])/2
fa=one(fa.trim_by_plane((0,0,1),zf))+neck_down(cx,conn.ZC)
tm(fa).export(D+'skins/forearm.stl')
to=load_('torso')-conn.socket((0,0,conn.BACK_Z),'-y'); tm(to).export(D+'skins/torso.stl')
json.dump({'wrist_x':cx,'wrist_z':conn.ZC},open(D+'work/wrist.json','w'))
print('forearm parts',len(fa.decompose()),'wrist x',round(cx,2),'section at face',[round(v,2) for v in s])

# ---- loose parts (print on the bed as built: onback puts h=0 down)
W=json.load(open(D+'work/wrist.json'))
def pinx():     # KASANE octagon pin, half length, lying, pointing -x from a collar at x=3.7
    return conn.pin(conn.PIN,conn.PINLEN/2+.05).rotate((0,90,0)).translate((0,-conn.PIN/2,0))
collar=box(3.7,5.2,0,SHOULDER,-SHOULDER/2,SHOULDER/2)
adapter_ball=pinx()+collar+box(5.1,9.2,NECK_H[0],NECK_H[1],-NECK_W/2,NECK_W/2)+ball(5.2+NECK_L,0)
adapter_socket=pinx()+collar+ring(0,0).rotate((0,90,0)).translate((5.2+4.2,0,0))
hands=[('hand_open_R',open_hand(1)),('hand_open_L',open_hand(-1)),('hand_fist_R',fist(1)),('hand_fist_L',fist(-1))]
def flat(m): return down(onback(m))
def fit_test():
    out=[]
    def dots(x,z,n): 
        d=M()
        for k in range(n): d+=M.cylinder(.7,.8,.8,24).rotate((90,0,0)).translate((x-2+k*2,-SHOULDER+.05,z))
        return d
    for i,d in enumerate((BALL-.1,BALL,BALL+.1)):
        x=i*12
        out.append((f'ball_{d:.2f}',box(x-SHOULDER/2,x+SHOULDER/2,0,SHOULDER,4,10)+box(x-NECK_W/2,x+NECK_W/2,*NECK_H,0,4.2)+ball(x,0,d)+dots(x,7,i+1)))
    for i,d in enumerate((SOCKET-.1,SOCKET,SOCKET+.1)):
        x=i*12
        out.append((f'socket_{d:.2f}',ring(x,-12,d)+box(x-SHOULDER/2,x+SHOULDER/2,0,RING_H,-22,-16.2)+dots(x,-19,i+1)))
    return out
def plate(fn,groups,width=80,gap=3):
    """groups: [(name,manifold in mesh coords)] laid out in rows on the bed"""
    objs=[];x=y=rowh=0
    for n,v in groups:
        v=flat(v); b=v.bounding_box(); w,h=b[3]-b[0],b[4]-b[1]
        if x+w>width: x=0; y+=rowh+gap; rowh=0
        objs.append((n,[(n,at(v,x,y))])); x+=w+gap; rowh=max(rowh,h)
    write(D+fn,objs)
parts=hands+[('adapter_pin_ball',adapter_ball),('adapter_pin_socket',adapter_socket)]
for n,v in parts:
    assert len(v.decompose())==1,(n,len(v.decompose()))
    tm(flat(v)).export(D+f'{n}.stl')
plate('d13_hands_adapters.3mf',parts,width=75)
ft=fit_test()
for n,v in ft: assert len(v.decompose())==1,n
plate('d13_fit_test.3mf',ft,width=40)
fig=trimesh.load(D+'work/fig.stl'); sh=[s for s in fig.split(only_watertight=False) if abs(s.volume)>5]
write(D+'d13_figure.3mf',[('figure',[(f'body{i+1}',onback(man_t(s))) for i,s in enumerate(sorted(sh,key=lambda s:-s.volume))])])
# ---- assembled checks on the built figure (gen.py turns the arm arm_out deg out about the shoulder)
sys.argv=['x',D+'work/fig.json']; from clash import B,J,pose
c=json.load(open('/home/claude/mh/joints_cfg.json'))['shoulder']['c']; t=math.radians(json.load(open('/home/claude/mh/joints_cfg.json'))['arm_out'])
Mb=np.eye(4); o=np.array([c[0],-c[1],c[2]]); Mb[:3,:3]=[[math.cos(t),0,-math.sin(t)],[0,1,0],[math.sin(t),0,math.cos(t)]]; Mb[:3,3]=o-Mb[:3,:3]@o
mv=lambda m,T:m.transform(np.asarray(T[:3,:4],float))
P={k:man(v) for k,v in B.items()}
for name,h in (('open',open_hand(1)),('fist',fist(1))):
    h=mv(h.translate((W['wrist_x'],0,W['wrist_z'])),Mb)
    for out in (0,4):
        T=pose(B,J,{'right_shoulder_out':out,'left_shoulder_out':out})
        hh=mv(h,T['forearm_r'])
        r={k:round((hh^mv(P[k],T[k])).volume(),2) for k in ('forearm_r','thigh_r','pelvis')}
        print('our',name,'hand, arms',10+out,'deg out: overlap mm3',r)

# ---- picture: version 1 | Dummy 13 version with our hands | wrist close-up
from tools import render
from PIL import Image, ImageDraw, ImageFont
def body_(m):
    t=tm(m); f=t.faces; p=t.vertices[f].reshape(-1,3); n=np.repeat(t.face_normals,3,axis=0)
    return dict(p=p,i=np.arange(len(p)).reshape(-1,3),n=n,vol=m.volume())
B2=dict(B); T=pose(B,J,{'right_shoulder_out':4,'left_shoulder_out':4})
hr=mv(open_hand(1).translate((W['wrist_x'],0,W['wrist_z'])),Mb)
for nm,h,fk in (('h_r',hr,'forearm_r'),('h_l',hr.mirror((1,0,0)),'forearm_l')): B2[nm]=body_(h); T[nm]=T[fk]
a=render(B2,T,[(0,3,(0,-8,80),170),(28,8,(0,-8,80),170)],W=480,H=900,out='/tmp/d13a.png')
b=render(B2,T,[(20,5,(23,-4,86),30)],W=480,H=900,out='/tmp/d13b.png')
sys.argv=['x',R+'work/plain.json']
from tools import load
B1,J1=load(R+'work/plain.json')
c_=render(B1,pose(B1,J1,{'right_shoulder_out':4,'left_shoulder_out':4}),[(0,3,(0,-8,80),170),(28,8,(0,-8,80),170)],W=480,H=900,out='/tmp/d13c.png')
o=Image.new('RGB',(2400,960),(244,244,245)); o.paste(c_,(0,60)); o.paste(a,(960,60)); o.paste(b,(1920,60))
dr=ImageDraw.Draw(o)
import glob
fp=(glob.glob('/usr/share/fonts/**/*CJK*',recursive=True) or [None])[0]
fnt=ImageFont.truetype(fp,34) if fp else ImageFont.load_default(34)
for x,t_ in ((20,'① 普通の可動版'),(980,'② Dummy 13対応版（実測・未印刷）'),(1940,'手首：6mmボール')): dr.text((x,12),t_,fill=(30,30,30),font=fnt)
o.save(D+'two_versions.png')

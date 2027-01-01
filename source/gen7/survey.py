"""twenty everyday poses: which parts run into each other, and how the posed figure (joints held) really comes to rest on a table"""
import sys,math,numpy as np; from see import *; from check import man; from stand import mass; from scipy.spatial import ConvexHull; from PIL import Image,ImageDraw,ImageFont
from tools import render; from multiprocessing import Pool
N=dict(an_r=(0,0),an_l=(0,0),sh_r=(0,8),sh_l=(0,8),el_r=12,el_l=12,wr_r=(0,0,90),wr_l=(0,0,90))
def q(**k): return dict(N,**k)
def both(**k): return {a+s:v for a,v in k.items() for s in('_r','_l')}
POSES={
 'natural stand':q(),
 'arms up':q(**both(sh=(175,12),el=5)),
 'salute':q(sh_r=(91,47),tw_r=36,el_r=125,wr_r=(9,8,28)),
 'hands on hips':q(**both(sh=(-48,34),tw=23,el=107,wr=(0,-5,85)),**both(hip=(0,8),an=(0,8))),
 'arms crossed':q(sh_r=(50,5),tw_r=86,el_r=106,wr_r=(-18,4,38),sh_l=(37,5),tw_l=89,el_l=94,wr_l=(-10,6,64)),
 'hand on heart':q(sh_r=(78,25),tw_r=89,el_r=129,wr_r=(3,-8,9)),
 'cross-legged':q(**both(hip=(88,42),lt=-80,kn=118,an=(20,0),sh=(35,15),tw=30,el=50)),
 'chair sit':q(**both(hip=(90,4),kn=88,an=(0,0),sh=(30,8),el=55)),
 'deep squat':q(**both(hip=(100,18),kn=118,an=(-10,5),lt=-25,sh=(85,10),el=10),waist=(20,0,0)),
 'half squat':q(**both(hip=(60,12),kn=64,an=(-4,8),sh=(75,8),el=10),waist=(15,0,0)),
 'one knee':q(hip_r=(90,5),kn_r=90,an_r=(0,0),hip_l=(0,5),kn_l=90,an_l=(45,0),sh_r=(35,8),el_r=60),
 'kneel sit':q(**both(hip=(48,6),kn=135,an=(45,0),sh=(25,8),el=40)),
 'walk':q(hip_r=(15,0),kn_r=0,an_r=(14,0),hip_l=(-8,0),kn_l=0,an_l=(-8,0),sh_r=(-20,8),sh_l=(20,8)),
 'lunge':q(hip_r=(70,4),kn_r=75,an_r=(0,0),hip_l=(-20,4),kn_l=5,an_l=(-8,0),sh_r=(60,15),sh_l=(-30,20)),
 'high kick':q(hip_r=(100,5),kn_r=0,an_r=(30,0),an_l=(-3,-9),sh_r=(-20,30),sh_l=(50,30),waist=(5,0,0)),
 'side lunge':q(hip_r=(0,40),an_r=(0,20),hip_l=(30,30),kn_l=45,an_l=(8,20),**both(sh=(0,60))),
 'one leg':q(an_r=(-2,-9),hip_l=(60,5),kn_l=90,**both(sh=(0,60))),
 'bow':q(**both(hip=(50,0),kn=0,an=(-8,0),sh=(40,8)),waist=(20,0,0),neck=(15,0,0)),
 'throw':q(hip_r=(-15,15),kn_r=10,an_r=(0,15),hip_l=(25,15),kn_l=25,an_l=(0,15),sh_r=(120,70),el_r=90,sh_l=(70,30),waist=(0,5,35),neck=(0,0,-40)),
 'crawl':q(**both(hip=(90,4),kn=90,an=(45,0),sh=(90,8),el=0,wr=(0,0,90)),neck=(-18,0,0))}
JOINT={frozenset(a) for a in(('head','torso'),('torso','pelvis'))}|{frozenset((a+s,b)) for s in('_r','_l') for a,b in(('upper_arm','torso'),('thigh','pelvis'))}|{frozenset((a+s,b+s)) for s in('_r','_l') for a,b in(('upper_arm','humerus'),('humerus','forearm'),('forearm','hand'),('thigh','femur'),('femur','shin'),('shin','foot'))}
def rest(P,T,feet=None):
    """the table under the figure: of all stable resting faces of its hull the one nearest to upright -> tilt, margin (deg), rotation"""
    V=np.concatenate([t.vertices@T[k][:3,:3].T+T[k][:3,3] for k,t in P.items()]); who=np.repeat(list(P),[len(t.vertices) for t in P.values()]); MA=mass(P); C=sum(m*(T[k][:3,:3]@c+T[k][:3,3]) for k,(m,c) in MA.items())/sum(m for m,_ in MA.values())
    h=ConvexHull(V); best=None
    for e in {tuple(a) for a in h.equations.round(4) if a[2]<-.5}:
        n=np.array(e[:3]); n/=np.linalg.norm(n); d=(V-V[(V@n).argmax()])@n; on=d>-.12; u=np.cross(n,[0,1,0]); u/=np.linalg.norm(u); w=np.cross(n,u); F=np.c_[V[on]@u,V[on]@w]; c=np.array([C@u,C@w])
        try: H=ConvexHull(F)
        except Exception: continue
        m=-(H.equations[:,:2]@c+H.equations[:,2]).max()
        if m<=0: continue
        height=(V[(V@n).argmax()]-C)@n; tip=math.degrees(math.atan2(m,height)); tilt=math.degrees(math.acos(-n[2])); back=math.degrees(math.atan2(n[1],-n[2]))
        if best is None or tilt-.3*min(tip,3)<best[0]: best=(tilt-.3*min(tip,3),tilt,tip,n,sorted(set(who[on])))
    return best
PRE={'crawl':90}; SEAT=('chair sit',)
# a joint's grip studs bite up to .85 mm3 by design (with GRIP=0 check.py finds nothing else there), so a joint counts as a hit only above .9
def one(a):
    name,p=a; P=load(); T=pose(p); X=trimesh.transformations.rotation_matrix(math.radians(PRE.get(name,0)),(1,0,0)); T={k:X@v for k,v in T.items()}; B={k:man(t).transform(T[k][:3]) for k,t in P.items()}; K=list(B); hit=[]
    for i,x in enumerate(K):
        for y in K[:i]:
            v=(B[x]^B[y]).volume()
            if v>(.9 if frozenset((x,y)) in JOINT else .02): hit.append((x,y,round(v,1)))
    foot=TUNED.get(name)
    if foot: tip,off,low,lean,n=foot[1]; r=(0,abs(lean),tip,-n,['soles']) if tip>.5 else None; n0=n
    elif name in SEAT: r=(0,0,9.,np.array((0,0,-1.)),['a support']); n0=-r[3]
    else: r=rest(P,T); n0=-r[3] if r else np.array((0,0,1.))
    return name,hit,r,n0
import os,pickle
TUNED=pickle.load(open(WORK+'tuned.pkl','rb')) if os.path.exists(WORK+'tuned.pkl') else {}
if __name__=='__main__':
    POSES.update({k:v[0] for k,v in TUNED.items()})
    with Pool(4) as p: R=p.map(one,POSES.items(),1)
    for n,h,r,_ in R: print(f'{n:14s}',f'rests on {",".join(r[4])} | tips at {r[2]:.1f} deg' if r else 'falls over','| HIT' if h else '',*h)
    P=load(); ims=[]
    for n,h,r,a in R:
        X=trimesh.transformations.rotation_matrix(math.radians(PRE.get(n,0)),(1,0,0)); ax=np.cross(a,[0,0,1]); s=np.linalg.norm(ax); R_=np.eye(4)
        if s>1e-6: R_=trimesh.transformations.rotation_matrix(math.atan2(s,a[2]),ax/s)
        T={k:R_@X@v for k,v in pose(POSES[n]).items()}; V=np.concatenate([t.vertices[::20]@T[k][:3,:3].T+T[k][:3,3] for k,t in P.items()]); c=(V.min(0)+V.max(0))/2
        i=render(B_(P),T,[(35,8,tuple(c),205)],W=420,H=480,out=WORK+'t.png',cols={k:np.array(v) for k,v in COL.items()}).convert('RGB'); bad=h or not r; t=n+('  COLLIDES' if h else '  FALLS' if not r else '  (on a seat)' if n in SEAT else f'  {r[2]:.0f}°'); ImageDraw.Draw(i).text((10,8),t,fill=(170,20,20) if bad else (20,20,20),font=ImageFont.load_default(22)); ims.append(i)
    w,h=ims[0].size; S=Image.new('RGB',(w*5,h*4)); [S.paste(i,(w*(k%5),h*(k//5))) for k,i in enumerate(ims)]; S.save(WORK+'survey.png')

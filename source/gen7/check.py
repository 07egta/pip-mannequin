"""gaps as printed, overlap over the whole range of every joint, captivity, overhang"""
import sys,numpy as np,math,json
from see import *; import manifold3d as m3
from mk import M
from spec import *
from multiprocessing import Pool
def man(t): return M(m3.Mesh(np.asarray(t.vertices,np.float32),np.asarray(t.faces,np.uint32)))
Q={}
def init(f): Q.update({k:man(v) for k,v in load(f).items()})
PAIRS=[('torso','head'),('torso','upper_arm_r'),('humerus_r','forearm_r'),('pelvis','torso'),('pelvis','thigh_r'),('femur_r','shin_r'),('shin_r','foot_r'),('forearm_r','hand_r'),('upper_arm_r','humerus_r'),('thigh_r','femur_r')]
def at(k,T): return Q[k].transform(T[k][:3])
def one(a):
    n,p,pr=a; T=pose(p); return n,p,pr,(at(pr[0],T)^at(pr[1],T)).volume()
def jobs():
    o=[]; A=lambda j,a,b: np.linspace(a,b,j)
    for n in('waist','neck'):
        j=J[n]; pr={'neck':('torso','head'),'waist':('pelvis','torso')}[n]
        for t in A(5,-j['turn'],j['turn']):
            for a in range(0,360,20):
                f=math.cos(math.radians(a)); s=math.sin(math.radians(a))*j['side']; f*=j['nod'][1] if f>0 else -j['nod'][0]; k=1-.45*abs(t)/j['turn']; o.append((n,{n:(f*k,s*k,t)},pr))
    for s in A(17,*J['shoulder']['swing']):
        for q in A(8,*J['shoulder']['out']): o.append(('shoulder',{'sh_r':(s,q)},('torso','upper_arm_r')))
    for e in A(24,-J['elbow']['back'],J['elbow']['bend']): o.append(('elbow',{'el_r':e},('humerus_r','forearm_r')))
    for f in A(17,*J['hip']['flex']):
        for q in A(7,0,hip_out_max(f)): o.append(('hip',{'hip_r':(f,q)},('pelvis','thigh_r')))
    for e in A(24,-J['knee']['back'],J['knee']['bend']): o.append(('knee',{'kn_r':e},('femur_r','shin_r')))
    for n,pr,key,f in(('ankle',('shin_r','foot_r'),'an_r',lambda p,q,t:((J['ankle']['bend'] if p>0 else J['ankle']['back'])*p,(J['ankle']['side'][1] if q>0 else -J['ankle']['side'][0])*q,t*J['ankle']['turn'])),('wrist',('forearm_r','hand_r'),'wr_r',lambda p,q,t:(J['wrist']['flex']*p,J['wrist']['dev']*q,t*J['wrist']['turn']))):
        for t in((-1,-.5,-.25,0,.25,.5,1) if n=='wrist' else (-1,0,1)):
            for r in(.5,1):
                for a in range(0,360,20): o.append((n,{key:f(r*math.cos(math.radians(a)),r*math.sin(math.radians(a)),t)},pr))
    for t in A(13,-J['armtwist']['turn'],J['armtwist']['turn']):
        o.append(('arm twist',{'tw_r':t},('upper_arm_r','humerus_r'))); o+=[('arm twist, elbow bent',{'tw_r':t,'el_r':e},('upper_arm_r','forearm_r')) for e in(60,90,110,125,135)]
    for t in A(13,-J['legtwist']['turn'],J['legtwist']['turn']):
        o.append(('thigh twist',{'lt_r':t},('thigh_r','femur_r'))); o+=[('thigh twist, knee bent',{'lt_r':t,'kn_r':e},('thigh_r','shin_r')) for e in(60,90,110,125,135)]
    return o
def gap(a): return a,Q[a[0]].min_gap(Q[a[1]],3.)
def capt(a):
    pr,p=a; T=pose(p); A,B=at(pr[0],T),at(pr[1],T); m=0; w=None
    for i in range(36):
        z=1-2*(i+.5)/36; t=i*2.39996; r=math.sqrt(1-z*z); d=np.array((r*math.cos(t),r*math.sin(t),z)); s=0
        while s<4 and (A^B.translate(tuple(d*s))).volume()<.5: s+=.2
        if s>m: m,w=s,d.round(1).tolist()
    return pr,p,round(m,2),w
def over(t): n=t.face_normals; a=t.area_faces; h=-t.triangles_center[:,1]; k=h>.25; return [round(float(a[k&(-n[:,1]<-math.cos(math.radians(x)))].sum())) for x in(50,40,30,20)]
if __name__=='__main__':
    f=sys.argv[1] if len(sys.argv)>1 else FIG; P=load(f)
    print('watertight',all(t.is_watertight for t in P.values()),'volume',round(sum(t.volume for t in P.values())),'bed contact',{k:round(t.area_faces[(t.face_normals[:,1]>.99)&(t.triangles_center[:,1]>-.05)].sum()) for k,t in P.items() if not k.endswith('_l')})
    print('overhang mm2 flatter than 50/40/30/20:',{k:over(t) for k,t in P.items() if not k.endswith('_l')})
    with Pool(4,init,(f,)) as p:
        ks=list(P); g=[p.apply_async(gap,((a,b),)) for i,a in enumerate(ks) for b in ks[i+1:] if not(a.endswith('_l') and b.endswith('_l'))]
        r=p.map(one,jobs(),8); c=p.map(capt,[(pr,{}) for pr in PAIRS]+[(('pelvis','thigh_r'),{'hip_r':(100,30)}),(('pelvis','thigh_r'),{'hip_r':(0,50)}),(('torso','upper_arm_r'),{'sh_r':(0,90)}),(('pelvis','torso'),{'waist':(20,0,0)}),(('pelvis','torso'),{'waist':(0,18,0)}),(('torso','head'),{'neck':(16,0,0)}),(('torso','head'),{'neck':(0,16,0)}),(('shin_r','foot_r'),{'an_r':45}),(('shin_r','foot_r'),{'an_r':(0,20)}),(('forearm_r','hand_r'),{'wr_r':(25,0,0)}),(('forearm_r','hand_r'),{'wr_r':(0,8,60)})],1); g=[x.get() for x in g]
    print('gaps <0.6:',{a[0]+'/'+a[1]:round(v,3) for a,v in g if v<.6})
    bad=[a for a,v in g if v<.27]; print('FUSED OR TOO CLOSE' if bad else 'all gaps ok',bad)
    for n in dict.fromkeys(x[0] for x in r):
        b=[x for x in r if x[0]==n]; w=max(b,key=lambda x:x[3]); print(f'{n}: {len(b)} poses, {sum(x[3]>.02 for x in b)} overlap, worst {w[3]:.3f} mm3 at {({k:np.round(v,0).tolist() for k,v in w[1].items()})}')
    for x in c: print('captive',*x)

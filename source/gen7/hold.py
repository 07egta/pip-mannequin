"""what the grip has to hold: the weight torque at each joint in a hard pose, and the squeeze (N, friction 0.3) the grip must give for it"""
import numpy as np,math; from see import *; from check import man
RHO=1.24e-3; g=9.81; P=load(); MA={k:(t.volume*RHO*g/1000,t.center_mass) for k,t in P.items()}
ARM=('upper_arm_r','humerus_r','forearm_r','hand_r'); LEG=('thigh_r','femur_r','shin_r','foot_r')
def torque(parts,j,own,p,arm=False):
    T=pose(p); c=np.array(J[j]['c'])*[1,-1,1]
    if arm: c=(m4(R3(Rh(AO),J['shoulder']['c']))@np.r_[c,1])[:3]
    o=(T[own]@np.r_[c,1])[:3]; F=sum(MA[k][0] for k in parts); x=sum(MA[k][0]*(T[k]@np.r_[MA[k][1],1])[:3] for k in parts)/F; return F*math.hypot(*(x-o)[:2])
UP=('torso','head')+ARM+tuple(k.replace('_r','_l') for k in ARM)
for n,parts,j,own,p,a,r in(('shoulder: arm straight out',ARM,'shoulder','torso',dict(sh_r=(0,90)),0,4.6),('elbow: forearm level',ARM[2:],'elbow','humerus_r',dict(sh_r=(90,12)),1,3.1),('wrist: hand level',ARM[3:],'wrist','forearm_r',dict(sh_r=(90,12)),1,2.5),('hip: leg held level in front',LEG,'hip','pelvis',dict(hip_r=(90,0)),0,5.),('knee: shin level',LEG[2:],'knee','femur_r',dict(hip_r=(90,0)),0,3.3),('ankle: one foot carries a 5 deg lean',tuple(k for k in P if not k.startswith('foot')),'ankle','shin_r',dict(hip_r=(0,0),),0,3.7),('waist: trunk bent 25 deg',UP,'waist','pelvis',dict(waist=(25,0,0)),0,5.6),('neck: head bent 30 deg',('head',),'neck','torso',dict(neck=(30,0,0)),0,4.4)):
    if j=='ankle': t=sum(MA[k][0] for k in parts)*77*math.sin(math.radians(5))/2
    else: t=torque(parts,j,own,p,a)
    print(f'{n:38s} {t:5.2f} N mm -> squeeze {t/r/.3:4.1f} N')

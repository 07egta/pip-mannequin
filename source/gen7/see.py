import pickle,sys,numpy as np,trimesh,math,json
from tools import render
from ren import B_
from mk import R3,Fx,Rh,Tz
from spec import J,AO
from common import FIG,W as WORK
def load(f=FIG): return {k:trimesh.Trimesh(v,t,process=False) for k,(v,t) in pickle.load(open(f,'rb')).items()}
F4=np.diag([1,-1,1,1.])
def m4(a): m=np.eye(4); m[:3]=a; return F4@m@F4
MIR=np.diag([-1,1,1,1.])
TOEI=m4(R3(Tz(-J['ankle']['toeout']),J['ankle']['c']))      # feet are printed toes out; angle 0 = straight
def pose(p):
    """p: waist/neck=(nod,side,turn), and per side s: sh_s=(swing,out) el_s, hip_s=(flex,out) kn_s an_s; everything relative to the torso; result body -> 4x4 in mesh axes"""
    T={}; f,s,t=p.get('waist',(0,0,0)); W=m4(R3(Tz(t)@Fx(-f)@Rh(s),J['waist']['c'])); T['pelvis']=np.eye(4); T['torso']=W
    f,s,t=p.get('neck',(0,0,0)); T['head']=W@m4(R3(Tz(t)@Fx(-f)@Rh(s),J['neck']['c']))
    A=m4(R3(Rh(AO),J['shoulder']['c']))
    for sd in 'rl':
        mi=(lambda m:m) if sd=='r' else (lambda m:MIR@m@MIR)
        sw,ou=p.get('sh_'+sd,(0,AO)); U=m4(R3(Fx(sw)@Rh(ou-AO),J['shoulder']['c'])); TW=A@m4(R3(Tz(p.get('tw_'+sd,0)),J['armtwist']['c']))@np.linalg.inv(A); E=TW@A@m4(R3(Fx(p.get('el_'+sd,0)),J['elbow']['c']))@np.linalg.inv(A)      # tw: the elbow's bend turned, + inwards
        T['upper_arm_'+sd]=W@mi(U); T['humerus_'+sd]=W@mi(U@TW); T['forearm_'+sd]=W@mi(U@E); w=p.get('wr_'+sd,(0,0,0)); T['hand_'+sd]=W@mi(U@E@A@m4(R3(Fx(w[1])@Rh(w[0])@Tz(w[2]),J['wrist']['c']))@np.linalg.inv(A))      # wr: (palm bend, tilt, twist)
        fl,ou=p.get('hip_'+sd,(0,0)); H=m4(R3(Fx(fl)@Rh(ou),J['hip']['c'])); LT=m4(R3(Tz(p.get('lt_'+sd,0)),J['legtwist']['c'])); K=LT@m4(R3(Fx(-p.get('kn_'+sd,0)),J['knee']['c'])); a3=p.get('an_'+sd,0); a3=tuple(a3)+(0,)*(3-len(a3)) if isinstance(a3,(tuple,list)) else (a3,0,0); N=m4(R3(Fx(-a3[0])@Rh(-a3[1])@Tz(a3[2]),J['ankle']['c']))      # an: toes down, or (toes down, sole inward, turn)
        T['thigh_'+sd]=mi(H); T['femur_'+sd]=mi(H@LT); T['shin_'+sd]=mi(H@K); T['foot_'+sd]=mi(H@K@N@TOEI)
    return T
COL={k:(.90,.87,.82) for k in('torso','pelvis','head')}; COL.update({a+'_'+s:(.90,.87,.82) for a in('upper_arm','humerus','forearm','hand','thigh','femur','shin','foot') for s in 'rl'})      # one colour: the figure is one body
def show(P,poses,views,out,W=430,H=900,col=True):
    from PIL import Image
    B=B_(P); ims=[]
    for p in poses: T=pose(p); ims.append(render(B,{k:T[k] for k in B},views,W=W,H=H,out=WORK+'t.png',cols={k:np.array(v) for k,v in COL.items()} if col else None))
    o=Image.new('RGB',(max(i.width for i in ims),H*len(ims))); [o.paste(i,(0,H*n)) for n,i in enumerate(ims)]; o.save(out)
if __name__=='__main__':
    P=load(); show(P,[{}],[(0,2,(0,-8,80),172),(40,5,(0,-8,80),172),(90,2,(0,-8,80),172),(180,2,(0,-8,80),172)],WORK+'figure.png')

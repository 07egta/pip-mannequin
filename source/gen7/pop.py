"""how hard is it to pull a ball out: for every direction, the largest interference on the way out (mm3) and the radial squeeze; the easiest way out counts"""
import sys,numpy as np,math; from see import *; from check import man; from multiprocessing import Pool; from common import FIG
PR=[('torso','head','neck'),('pelvis','torso','waist'),('torso','upper_arm_r','shoulder'),('pelvis','thigh_r','hip'),('shin_r','foot_r','ankle'),('forearm_r','hand_r','wrist'),('humerus_r','forearm_r','elbow'),('femur_r','shin_r','knee'),('upper_arm_r','humerus_r','armtwist'),('thigh_r','femur_r','legtwist')]
def dirs(n=90):
    for i in range(n): z=1-2*(i+.5)/n; t=i*2.39996; r=math.sqrt(1-z*z); yield np.array((r*math.cos(t),r*math.sin(t),z))
def one(a):
    x,y,j,p=a; P=load(); T=pose(p); A,B=man(P[x]).transform(T[x][:3]),man(P[y]).transform(T[y][:3]); best=(9e9,None)
    for d in dirs():
        m=0
        for s in np.arange(.6,9,.6):
            m=max(m,(A^B.translate(tuple(d*s))).volume())
            if m>best[0]: break
        if m<best[0]: best=(m,d.round(1).tolist())
    return j,p,round(best[0],1),best[1]
if __name__=='__main__':
    only=sys.argv[1:]
    X=[(*q,{}) for q in PR]+[('upper_arm_r','humerus_r','armtwist',{'tw_r':90}),('thigh_r','femur_r','legtwist',{'lt_r':45}),('shin_r','foot_r','ankle',{'an_r':45}),('shin_r','foot_r','ankle',{'an_r':(0,20)}),('forearm_r','hand_r','wrist',{'wr_r':(25,0,0)}),('pelvis','thigh_r','hip',{'hip_r':(0,50)}),('torso','upper_arm_r','shoulder',{'sh_r':(0,90)})]
    X=[x for x in X if not only or x[2] in only]
    with Pool(4) as p:
        for r in p.imap(one,X,1): print(*r)

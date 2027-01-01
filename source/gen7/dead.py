"""where does a joint NOT grip: overlap of the grip bumps along every motion, and the angles at which nothing rubs"""
import sys,numpy as np; import check as c; from check import *
def line(n,pr,key,f,a,b,n_=31): return [(n,x,{key:f(x)},pr) for x in np.linspace(a,b,n_)]
def jobs():
    o=[]; S,H,N,W_,A_,R_=J['shoulder'],J['hip'],J['neck'],J['waist'],J['ankle'],J['wrist']
    for a in(8,45,88): o+=line(f'shoulder swing, {a} out',('torso','upper_arm_r'),'sh_r',lambda x,a=a:(x,a),*S['swing'])
    for a in(0,90): o+=line(f'shoulder out, swing {a}',('torso','upper_arm_r'),'sh_r',lambda x,a=a:(a,x),*S['out'])
    for a in(0,25): o+=line(f'hip flex, {a} out',('pelvis','thigh_r'),'hip_r',lambda x,a=a:(x,a),*H['flex'])
    for a in(0,60): o+=line(f'hip out, flex {a}',('pelvis','thigh_r'),'hip_r',lambda x,a=a:(a,x),0,hip_out_max(a))
    o+=line('elbow',('humerus_r','forearm_r'),'el_r',float,-3,135,47)+line('knee',('femur_r','shin_r'),'kn_r',float,-3,135,47)
    o+=line('arm twist',('upper_arm_r','humerus_r'),'tw_r',float,-90,90)+line('thigh twist',('thigh_r','femur_r'),'lt_r',float,-80,80)
    for n,pr,j in(('neck',('torso','head'),N),('waist',('pelvis','torso'),W_)): o+=line(n+' nod',pr,n,lambda x:(x,0,0),*j['nod'])+line(n+' side',pr,n,lambda x:(0,x,0),-j['side'],j['side'])+line(n+' turn',pr,n,lambda x:(0,0,x),-j['turn'],j['turn'])
    o+=line('ankle toes',('shin_r','foot_r'),'an_r',lambda x:(x,0),-A_['back'],A_['bend'])+line('ankle side',('shin_r','foot_r'),'an_r',lambda x:(0,x),*A_['side'])
    for a in(0,90): o+=line(f'wrist bend, twist {a}',('forearm_r','hand_r'),'wr_r',lambda x,a=a:(x,0,a),-R_['flex'],R_['flex'])
    return o+line('wrist twist',('forearm_r','hand_r'),'wr_r',lambda x:(0,0,x),-180,180,61)
def f(a): n,x,p,pr=a; return n,x,c.one((n,p,pr))[3]
if __name__=='__main__':
    with Pool(4,init,(FIG,)) as p: R=p.map(f,jobs(),8)
    for n in dict.fromkeys(r[0] for r in R):
        b=[r for r in R if r[0]==n]; dead=[round(x) for _,x,v in b if v<.008]; print(f'{n:24s} grips at {100*(1-len(dead)/len(b)):3.0f}%  typical {np.median([v for *_,v in b]):.3f} mm3  nothing rubs at',dead)

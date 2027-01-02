"""help a pose find its balance: nudge its joints inside their ranges until the feet lie flat and the tip angle is best; and how close the hand comes to places on the body"""
import sys,time; from survey import *; from spec import J
from spec import hip_out_max
LIM=dict(hip=((-20,90),(0,45)),kn=((-3,125),),an=((-J['ankle']['back'],45),(-10,20)),lt=((-80,80),),waist=((-25,18),(-18,18),(-45,45)),sh=((-60,180),(5,90)),el=((-3,115),))
from scipy.spatial import cKDTree
import balance as ba
P=load(); ba.P={k:t for k,t in P.items()}
HV={k:type('t',(),dict(vertices=t.vertices[ConvexHull(t.vertices).vertices]))() for k,t in P.items()}
GOAL={ # joints free to move (right = left when sym), feet that carry, how far a joint may leave the sketch, arms too
 'half squat':('hip kn an waist sh',('foot_r','foot_l'),1,22),'deep squat':('hip kn an lt waist sh',('foot_r','foot_l'),1,25),**{k:('an',('foot_r','foot_l'),1,3) for k in('natural stand','arms up','salute','hands on hips','arms crossed','hand on heart')},'bow':('hip an waist sh',('foot_r','foot_l'),1,20),
 'walk':('hip kn an waist sh',('foot_r','foot_l'),0,12),'lunge':('hip kn an waist sh',('foot_r','foot_l'),0,25),'high kick':('hip an waist sh',('foot_l',),0,20),
 'side lunge':('hip kn an waist sh',('foot_r','foot_l'),0,15),'one leg':('hip an waist sh',('foot_r',),0,15),'throw':('hip kn an waist',('foot_r','foot_l'),0,15)}
SOLES={k:ba.sole(P[k]) for k in('foot_r','foot_l')}
def stands(p,feet):      # the sole of the first foot is the floor: margin in degrees, other sole off the floor, lowest other part
    T=pose(p); m=feet[0]; n=T[m][:3,:3]@ba.N0F[m]; n/=np.linalg.norm(n); S=[SOLES[k]@T[k][:3,:3].T+T[k][:3,3] for k in feet]; z=(S[0]@n).mean(); off=max(np.abs(s@n-z).max() for s in S); C=sum(w*(T[k][:3,:3]@c+T[k][:3,3]) for k,(w,c) in MA.items())/MT
    u=np.cross(n,[0,1,0]); u/=np.linalg.norm(u); w=np.cross(n,u); H=ConvexHull(np.c_[np.concatenate(S)@u,np.concatenate(S)@w]); d=-(H.equations[:,:2]@[C@u,C@w]+H.equations[:,2]).max(); low=min((t.vertices@(T[k][:3,:3].T@n) ).min()+T[k][:3,3]@n for k,t in HV.items() if k not in feet)-z
    return math.degrees(math.atan2(d,C@n-z)),off,low,math.degrees(math.atan2(-n[1],n[2])),n
MA=mass(P); MT=sum(m for m,_ in MA.values())
def tune(n):
    r=np.random.default_rng(3); p=dict(POSES[n],waist=POSES[n].get('waist',(0,0,0))); mv,feet,sym,room=GOAL[n]; mv=mv.split(); keys=[k for k in p if k.split('_')[0] in mv]; p0=p; t0=time.time()
    def score(p):
        tip,off,low,lean,_=stands(p,feet); far=sum(np.abs(np.atleast_1d(p[k])-np.atleast_1d(p0[k])).sum() for k in keys); return min(tip,4.)+.15*min(tip-4,0)-3*max(0,off-.15)-2*max(0,.3-low)-.01*far
    b=score(p); best=(b,p)
    while time.time()-t0<11:
        q_=dict(p)
        for k in r.choice(keys,min(len(keys),int(r.integers(1,4))),False):
            L=LIM[k.split('_')[0]]; v=np.atleast_1d(np.array(q_[k],float)).copy(); v0=np.atleast_1d(np.array(p0[k],float))
            for i in range(min(len(v),len(L))):
                if not(k=='waist' and i>0 and sym) and r.random()<.7: v[i]=np.clip(np.clip(v[i]+r.normal()*r.choice([6,1.5,.3]),v0[i]-room,v0[i]+room),*L[i])
            if k[:2]=='an' and len(v)>1:      # nod and side tilt share one ellipse, as in the built joint
                e=math.hypot(v[0]/J['ankle']['bend' if v[0]>0 else 'back'],v[1]/abs(J['ankle']['side'][1 if v[1]>0 else 0])); v[:2]=v[:2]/max(e,1)
            if k=='waist': v[:2]=v[:2]/max(math.hypot(v[0]/J['waist']['nod'][1 if v[0]>0 else 0],v[1]/J['waist']['side'])/(1-.45*abs(v[2])/J['waist']['turn']),1)
            if k.startswith('hip'): v[1]=min(v[1],hip_out_max(v[0]))      # the deeper the bend, the less it opens
            q_[k]=tuple(v) if np.ndim(q_[k]) else float(v[0])
            if sym and k[-2:] in('_r','_l'): q_[k[:-1]+('l' if k[-1]=='r' else 'r')]=q_[k]
        c=score(q_)
        if c>b or r.random()<math.exp((c-b)/.03): p,b=q_,c
        if b>best[0]: best=(b,p)
    return n,best[1],stands(best[1],feet)
def reach(twist):
    """closest the right palm gets to places on the body; twist = range of a turn in the upper arm that the figure does not have"""
    r=np.random.default_rng(1); T0=pose({}); A=m4(R3(Rh(AO),J['shoulder']['c'])); palm=A@np.array([J['wrist']['c'][0],-3.,70.,1.]); G={'chin':(0,-20,141),'brow':(6,-19,153),'other shoulder':(-15,-15,127),'hip side':(16,-8,92),'belly':(3,-17,108),'other hand (middle, in front)':(0,-28,112),'back of waist':(4,2,104)}; best={k:(99,) for k in G}
    for _ in range(25000):
        sw,ou,el,tw=r.uniform(-60,180),r.uniform(5,90),r.uniform(-3,115),r.uniform(-twist,twist) if twist else 0; w=(r.uniform(-25,25),0)
        E=A@m4(R3(Tz(tw),J['elbow']['c']))@m4(R3(Fx(el),J['elbow']['c']))@m4(R3(Rh(w[0]),J['wrist']['c']))@np.linalg.inv(A); x=(m4(R3(Fx(sw)@Rh(ou-AO),J['shoulder']['c']))@E@palm)[:3]
        for k,v in G.items():
            d=np.linalg.norm(x-v)
            if d<best[k][0]: best[k]=(d,round(sw),round(ou),round(el),round(tw))
    return twist,{k:tuple(np.round(v,1)) for k,v in best.items()}
if __name__=='__main__':
    import pickle
    with Pool(4) as p:
        a=p.map_async(tune,list(GOAL),1); R=p.map(reach,(0,70),1); R2=a.get()
    for n,q_,b in R2: print(f'{n:11s} tips at {b[0]:5.1f} soles off {b[1]:.2f} rest above {b[2]:5.1f} pelvis leans {b[3]:4.0f} |',{k:np.round(v).tolist() for k,v in q_.items() if k.split("_")[0] in('hip','kn','an','waist') and not(k.endswith('_l') and q_.get(k[:-1]+'r')==v)})
    for t,d in R: print('upper-arm turn',t,{k:float(v[0]) for k,v in d.items()})
    pickle.dump({n:(q_,b) for n,q_,b in R2},open(WORK+'tuned.pkl','wb'))

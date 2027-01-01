"""find arm angles that bring the hand to a place on the body without running into anything"""
import numpy as np,math,pickle,sys; from see import *; from check import man; from multiprocessing import Pool
A=m4(R3(Rh(AO),J['shoulder']['c'])); Ai=np.linalg.inv(A); wx=J['wrist']['c'][0]
TIP=A@np.array([wx+.5,-1.,64.,1]); PALM=A@np.array([wx,-3.,72.,1]); NRM=(A@np.array([0,-1.,0,0]))[:3]      # fingertip, palm, where the palm looks
# point of the hand, place in the trunk's frame (right side), where the palm should look, pose of the rest
GOALS={'salute':('tip',(7.5,-15,155),(-.3,.5,-.8),{}),'chin':('tip',(2.5,-19,140.5),(0,1,.3),{'neck':(12,0,0)}),'hip':('palm',(16.5,-9,93),(-1,.3,0),{}),'cross':('palm',(-15.5,-16,114),(.6,.8,0),{}),'heart':('palm',(-4,-20,124),(0,1,0),{}),'low cross':('palm',(-14,-17,106),(.5,.8,0),{}),'behind':('palm',(3,3,104),(0,-1,0),{})}
def mats(f,a,c): n=len(a); m=np.tile(np.eye(4),(n,1,1)); m[:]=[m4(R3(f(v),c)) for v in a]; return m
def find(g):
    pt,to,nr,rest=GOALS[g]; r=np.random.default_rng(5); n=60000; G=lambda lo,hi,n=n:r.uniform(lo,hi,n); nr=np.array(nr,float); nr/=np.linalg.norm(nr)
    ang=np.c_[G(-60,180),G(5,90),G(-90,90),G(0,135),G(-25,25),G(-8,8),G(-180,180)]; P0=load(); stepn=0; best=None
    def fk(v):
        J_=J; W=Ai; o=[]; 
        def M_(f,a,c): return np.array([m4(R3(f(x),c)) for x in a])
        U=M_(Fx,v[:,0],J['shoulder']['c'])@M_(Rh,v[:,1]-AO,J['shoulder']['c']); T=U@A@M_(Tz,v[:,2],J['armtwist']['c'])@M_(Fx,v[:,3],J['elbow']['c'])@M_(Fx,v[:,5],J['wrist']['c'])@M_(Rh,v[:,4],J['wrist']['c'])@M_(Tz,v[:,6],J['wrist']['c'])@Ai; return T
    def cost(v): T=fk(v); x=(T@(TIP if pt=='tip' else PALM))[:,:3]; u=T[:,:3,:3]@NRM; return np.linalg.norm(x-to,axis=1)+4.*(1-u@nr)
    v=ang[:12000]; c=cost(v)
    for s in(20,9,4,2):      # narrow down
        k=np.argsort(c)[:250]; w=np.repeat(v[k],12,0)+r.normal(size=(3000,7))*s*np.array([1,1,1,1,.5,.2,1.5]); w=np.clip(w,[-60,5,-90,-3,-25,-8,-180],[180,90,90,135,25,8,180]); v=np.r_[v[k],w]; c=np.r_[c[k],cost(w)]
    B={k:man(t) for k,t in P0.items()}; arm=('upper_arm_r','humerus_r','forearm_r','hand_r'); ok=None; seen=[]
    for i in np.argsort(c):
        if any(np.abs(v[i]-q).max()<3 for q in seen): continue
        seen.append(v[i]); a=v[i]; p=dict(rest,sh_r=(a[0],a[1]),tw_r=a[2],el_r=a[3],wr_r=(a[4],a[5],a[6])); T=pose(p); q={k:B[k].transform(T[k][:3]) for k in B}
        hit=sum((q[x]^q[y]).volume() for x in arm for y in q if y not in arm and not(x=='upper_arm_r' and y=='torso'))+sum((q[x]^q[y]).volume() for x,y in(('upper_arm_r','forearm_r'),('upper_arm_r','hand_r'),('humerus_r','hand_r')))
        if hit<.02: ok=(float(c[i]),p); break
        if len(seen)>150: break
    return g,ok,float(c.min())
if __name__=='__main__':
    with Pool(4) as p: R=p.map(find,GOALS,1)
    for g,o,m in R: print(f'{g:10s} best without collision',None if not o else (round(o[0],1),{k:np.round(v).tolist() for k,v in o[1].items()}),'| ignoring collisions %.1f'%m)
    pickle.dump({g:o[1] for g,o,_ in R if o},open(WORK+'hands.pkl','wb'))

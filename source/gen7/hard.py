"""twenty hard poses, near the ends of the joints: balance tuned inside the ranges, then which parts run into each other, how far the (stiff) figure can tip, which joints are at their end"""
import sys,time; import settle as S; from survey import *; from spec import J,hip_out_max
P=S.P; X_=lambda a,ax=(1,0,0):trimesh.transformations.rotation_matrix(math.radians(a),ax); rng=lambda k:S.LIM[k]
LIM=dict(S.LIM,tw=((-90,90),),wr=((-35,35),(-10,10),(-180,180)),neck=((-15,16),(-16,16),(-80,80))); L_,R_F=('foot_l',),('foot_r',); FF=('foot_r','foot_l'); HH=('hand_r','hand_l')
# name: (pose, parts that should carry it, start rotation (deg about x, about y), joints free to move, room, camera)
H={
 'tree':(q(an_r=(0,-6),hip_l=(45,45),lt_l=-70,kn_l=120,an_l=(30,0),**both(sh=(175,8),el=0)),R_F,(0,0),'hip_r an_r waist sh',15,(20,8)),
 'warrior 3':(q(hip_r=(75,0),hip_l=(-20,0),an_l=(40,0),an_r=(0,-6),waist=(-10,0,0),neck=(-15,0,0),**both(sh=(165,8),el=0)),R_F,(0,0),'hip_r an_r waist sh kn_r',18,(75,6)),
 'side kick':(q(hip_r=(0,42),an_r=(0,10),hip_l=(20,45),kn_l=0,an_l=(-10,0),waist=(0,10,0),sh_r=(50,25),sh_l=(20,60),el_r=100,el_l=40),R_F,(0,0),'hip_r an_r waist sh',18,(10,6)),
 'front kick':(q(hip_r=(-15,5),an_r=(-5,-6),hip_l=(90,5),kn_l=0,an_l=(-10,0),sh_r=(60,20),sh_l=(-30,30),el_r=90,el_l=40),R_F,(0,0),'hip_r an_r waist sh kn_r',18,(60,6)),
 'crane':(q(hip_l=(90,5),kn_l=100,an_l=(40,0),an_r=(0,-6),**both(sh=(20,88),el=35,wr=(30,0,0))),R_F,(0,0),'hip_r an_r waist kn_r',15,(25,6)),
 'sprint':(q(hip_r=(-20,0),kn_r=5,an_r=(5,-6),hip_l=(85,5),kn_l=95,an_l=(-5,0),sh_r=(60,10),sh_l=(-55,12),el_r=90,el_l=90,waist=(5,0,20),neck=(0,0,-20)),R_F,(0,0),'hip_r an_r waist kn_r',15,(60,6)),
 'quad stretch':(q(hip_r=(0,0),an_r=(0,-6),hip_l=(-18,3),kn_l=125,an_l=(20,0),sh_l=(-45,10),el_l=20,sh_r=(170,10),el_r=0),R_F,(0,0),'hip_r an_r waist sh_r',15,(70,6)),
 'pistol squat':(q(hip_r=(90,5),kn_r=110,an_r=(-10,-3),hip_l=(90,10),kn_l=0,an_l=(-10,0),waist=(18,0,0),**both(sh=(90,10),el=0)),R_F,(0,0),'hip kn_r an_r waist sh',22,(60,8)),
 'back bend':(q(**both(hip=(-20,8),kn=35,an=(-10,0),sh=(150,15),el=10),waist=(-24,0,0),neck=(-15,0,0)),FF,(0,0),'hip kn an waist sh',20,(80,6)),
 'sumo':(q(**both(hip=(65,40),lt=-45,kn=95,an=(0,8),sh=(50,25),tw=20,el=50),waist=(10,0,0)),FF,(0,0),'hip kn an lt waist sh',25,(15,8)),
 'hero landing':(q(hip_r=(90,20),kn_r=95,an_r=(0,5),hip_l=(40,8),kn_l=110,an_l=(40,0),sh_l=(62,10),el_l=3,sh_r=(-50,60),el_r=10,waist=(18,0,0),neck=(-15,0,0)),('hand_l','foot_r','femur_l'),(50,0),'hip kn an waist sh_l el_l wr_l',30,(-40,8)),
 'sprint start':(q(hip_r=(90,0),kn_r=75,an_r=(0,0),hip_l=(60,0),kn_l=60,an_l=(-5,0),**both(sh=(100,8),el=0),waist=(10,0,0),neck=(-15,0,0)),('hand_r','hand_l','foot_r','foot_l'),(60,0),'hip kn an waist sh el wr',30,(75,8)),
 'push-up':(q(**both(hip=(0,3),kn=0,an=(-5,0),sh=(80,12),el=5),neck=(-15,0,0)),FF+HH,(70,0),'hip an sh el wr waist',20,(75,8)),
 'bridge':(q(**both(hip=(-20,8),kn=75,an=(20,0),sh=(180,10),el=10),waist=(-26,0,0),neck=(-15,0,0)),FF+HH,(-90,0),'hip kn an sh el wr',25,(75,8)),
 'crab':(q(**both(hip=(50,10),kn=90,an=(10,0),sh=(-50,15),el=5),neck=(10,0,0)),FF+HH,(-60,0),'hip kn an sh el wr waist',25,(60,8)),
 'side plank':(q(sh_r=(0,85),el_r=0,sh_l=(0,88),el_l=0,an_r=(0,15),hip_r=(0,0),hip_l=(35,0),kn_l=40,lt_l=-75,an_l=(0,0)),('hand_r','foot_r','foot_l'),(0,65),'hip an sh_r wr_r waist el_r lt_l kn_l',30,(10,8)),
 'L-sit':(q(**both(hip=(90,10),kn=0,an=(30,0),sh=(85,10),el=0),waist=(10,0,0)),('pelvis','thigh_r','thigh_l'),(-5,0),'hip sh waist',20,(65,8)),
 'handstand':(q(**both(hip=(0,2),kn=0,an=(40,0),sh=(175,10),el=0),neck=(-15,0,0)),HH,(180,0),'hip sh el wr waist',18,(35,6)),
 'headstand':(q(**both(hip=(5,10),kn=5,an=(40,0),sh=(70,18),el=90)),('head',)+HH,(180,0),'hip sh el wr waist kn neck',30,(215,6)),
 'front split':(q(hip_r=(90,2),kn_r=0,an_r=(40,0),hip_l=(-20,2),kn_l=20,an_l=(45,0),**both(sh=(20,70),el=0),waist=(-10,0,0)),None,(0,0),'hip waist kn_l',15,(65,8))}
HV={k:v.vertices for k,v in S.HV.items()}; HV={k:v[ConvexHull(v,qhull_options='Qt').vertices] for k,v in HV.items()}; NM=list(HV); WHO=np.repeat(np.arange(len(NM)),[len(v) for v in HV.values()]); small=np.concatenate([v for v in HV.values()])
def touch(p,want,up,V=None):
    """every stable resting face of the posed, stiff figure; the best one for what it should stand on -> score, tip angle, normal, parts"""
    T=pose(p); W=np.concatenate([HV[k]@T[k][:3,:3].T+T[k][:3,3] for k in NM]); C=sum(m*(T[k][:3,:3]@c+T[k][:3,3]) for k,(m,c) in S.MA.items())/S.MT; h=ConvexHull(W); best=None; E=h.equations; E=E[E[:,:3]@up<-.45]
    for e in np.unique(E.round(3),axis=0):
        n=e[:3]/np.linalg.norm(e[:3]); s=W@n; d=s-s.max(); on=d>-.1; u=np.cross(n,[.1,1,.2]); u/=np.linalg.norm(u); w=np.cross(n,u)
        try: K=ConvexHull(np.c_[W[on]@u,W[on]@w])
        except Exception: continue
        m=-(K.equations[:,:2]@[C@u,C@w]+K.equations[:,2]).max()
        if m<=0: continue
        tip=math.degrees(math.atan2(m,s.max()-C@n)); who={NM[i] for i in set(WHO[on])}; miss=sum(max(0,-d[WHO==NM.index(k)].max()) for k in want) if want else 0; extra=len(who-set(want)) if want else 0; lean=math.degrees(math.acos(np.clip(-n@up,-1,1)))
        sc=min(tip,8)-.6*miss-1.5*extra-.05*lean
        if best is None or sc>best[0]: best=(sc,tip,-n,sorted(who))
    return best
def clip(k,v,p0,room):
    b=k.split('_')[0]; L=LIM[b]; v=np.array([np.clip(np.clip(a,c-room,c+room),*l) for a,c,l in zip(v,p0,L)]+list(v[len(L):]))
    if b=='an' and len(v)>1: v[:2]/=max(math.hypot(v[0]/J['ankle']['bend' if v[0]>0 else 'back'],v[1]/abs(J['ankle']['side'][1 if v[1]>0 else 0])),1)
    if b in('waist','neck'): j=J[b]; v[:2]/=max(math.hypot(v[0]/j['nod'][1 if v[0]>0 else 0],v[1]/j['side'])/(1-.45*abs(v[2])/j['turn']),1)
    if b=='wr': v[:2]/=max(math.hypot(v[0]/35,v[1]/10),1)
    if b=='hip': v[1]=min(v[1],hip_out_max(v[0]))
    return v
def fix(p): return {k:(lambda v:tuple(v) if np.ndim(p[k]) else float(v[0]))(clip(k,np.atleast_1d(np.array(p[k],float)),np.atleast_1d(np.array(p[k],float)),999)) for k in p}
def tuned(n,sec=14):
    p,want,pre,mv,room,_=H[n]; p=fix(dict(dict(waist=(0,0,0)),**p)); up=np.linalg.inv((X_(pre[1],(0,1,0))@X_(pre[0]))[:3,:3])@np.array([0,0,1.]); mv=mv.split(); keys=[k for k in p if k in mv or k.split('_')[0] in mv]; p0=p; r=np.random.default_rng(5); foot=want is not None and set(want)<=set(FF); t0=time.time()
    def score(p):
        far=.008*sum(np.abs(np.atleast_1d(p[k])-np.atleast_1d(p0[k])).sum() for k in keys)
        if foot: tip,off,low,lean,_=S.stands(p,want); return min(tip,4.)+.1*min(tip-4,0)-3*max(0,off-.1)-2*max(0,.4-low)-far
        b=touch(p,want,up); return (b[0] if b else -30)-far
    sym=all(p.get(k[:-1]+'l')==p[k] for k in p if k.endswith('_r')); b=score(p); best=(b,p); c0=b
    while time.time()-t0<sec:
        q_=dict(p)
        for k in r.choice(keys,min(len(keys),int(r.integers(1,4))),False):
            v=np.atleast_1d(np.array(q_[k],float)).copy()
            for i in range(len(v)):
                if not(sym and k=='waist' and i>0) and not(k[:2]=='wr' and i==2) and r.random()<.7: v[i]+=r.normal()*r.choice([6,1.5,.3])
            v=clip(k,v,np.atleast_1d(np.array(p0[k],float)),room); q_[k]=tuple(v) if np.ndim(q_[k]) else float(v[0])
            if sym and k[-2:] in('_r','_l'): q_[k[:-1]+('l' if k[-1]=='r' else 'r')]=q_[k]
        c=score(q_)
        if c>b or r.random()<math.exp((c-b)/.05): p,b=q_,c
        if b>best[0]: best=(b,p)
    p=best[1]
    if foot: tip,off,low,lean,nn=S.stands(p,want); ok=tip>0; who=list(want); up_=nn
    else: a=touch(p,want,up); ok=a is not None; tip,up_,who=(a[1],a[2],a[3]) if a else (0,up,[]); off=low=0
    T=pose(p); B={k:man(t).transform(T[k][:3]) for k,t in P.items()}; K=list(B); hit=[(x,y,round(v,1)) for i,x in enumerate(K) for y in K[:i] for v in [(B[x]^B[y]).volume()] if v>(.9 if frozenset((x,y)) in JOINT else .02)]
    end=[k for k,v in p.items() if k.split('_')[0] in('hip','kn','an','sh','el','waist','tw','lt') and any(abs(a-l)<.6 for a,L in zip(np.atleast_1d(v),LIM[k.split('_')[0]]) for l in L if abs(l)>6)]
    return n,p,ok,tip,up_,who,hit,end,off,low
def picture(a):
    n,p,ok,tip,up,who,hit,end,*_=a; ax=np.cross(up,[0,0,1]); s=np.linalg.norm(ax); R_=np.eye(4)
    if s>1e-6: R_=trimesh.transformations.rotation_matrix(math.atan2(s,up[2]),ax/s)
    elif up[2]<0: R_=X_(180)
    T={k:R_@v for k,v in pose(p).items()}; V=np.concatenate([HV[k]@T[k][:3,:3].T+T[k][:3,3] for k in NM]); lo,hi=V.min(0),V.max(0); c=(lo+hi)/2; G=dict(P); G['floor']=trimesh.creation.box((150,150,1.5)); T['floor']=trimesh.transformations.translation_matrix((c[0],c[1],lo[2]-.75)); cam=H[n][5]
    i=render(B_(G),T,[(cam[0],cam[1],tuple(c),max(170,1.15*(hi[2]-lo[2]),1.2*(abs(math.cos(math.radians(cam[0])))*(hi[0]-lo[0])+abs(math.sin(math.radians(cam[0])))*(hi[1]-lo[1]))))],W=480,H=520,out=WORK+f'h_{n.replace(" ","_")}.png',cols=dict({k:np.array(v) for k,v in COL.items()},floor=np.array((.70,.76,.82)))).convert('RGB'); bad=hit or not ok; ImageDraw.Draw(i).text((12,8),n+('  FALLS' if not ok else f'  {tip:.1f}°')+('  TOUCHES' if hit else ''),fill=(180,20,20) if bad else (20,20,20),font=ImageFont.load_default(24)); return i
if __name__=='__main__':
    F=WORK+'hard.pkl'; O=pickle.load(open(F,'rb')) if os.path.exists(F) else {}; a=sys.argv[1] if len(sys.argv)>1 else ''; want=[] if a=='draw' else a.split(',') if a else list(H)      # names to tune again, or "draw": only the picture
    with Pool(4) as pl:
        R=pl.map(tuned,want,1); O.update({r[0]:r for r in R}); pickle.dump(O,open(F,'wb')); ims=pl.map(picture,[O[n] for n in H if n in O],1)
    for n,p,ok,tip,up,who,hit,end,off,low in R or O.values(): print(f'{n:13s}',f'{"stands" if ok else "FALLS"} tip {tip:.1f} on {",".join(who)}',f'soles off {off:.2f} rest above {low:.1f}' if off or low else '','| at end:',' '.join(end),'| HIT' if hit else '',*hit)
    w,h=ims[0].size; s=Image.new('RGB',(w*5,h*-(-len(ims)//5)),(245,245,245)); [s.paste(i,(w*(k%5),h*(k//5))) for k,i in enumerate(ims)]; s.save(WORK+'hard.png')

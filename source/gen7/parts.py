from mk import *
import pickle
hip,kn,an,sh,el,nk,wa,wr,at_,lt=[J[k] for k in('hip','knee','ankle','shoulder','elbow','neck','waist','wrist','armtwist','legtwist')]
SOLE_Z=.3; SLEEVE=8.4     # the sleeve's bed side ends here, before it gets paper thin
def rounded(f,g,j):      # the limb turns round where it is split across, so that it still matches after a twist
    (ch,R),c=j['round'],j['c']; cyl=np.hypot(g.x-c[0],g.h-ch)-R; cyl=smax(cyl,((.6*(np.abs(g.x-c[0])-.36*R)-g.h)*.857),1.); w=np.exp(-np.maximum(np.abs(g.z-j['split'])-1.2,0)**2/(2*(.3*R)**2)).astype(np.float32); f=f+w*(cyl-f)
    q=j['r']+SG; boss=smax(sph(g,c,q+.95),((.9*(np.abs(g.x-c[0])-.72*q)-g.h)*.72),.6); return smin(f,boss,1.2)      # enough flesh round the ball, at the back too
def split(F,g,j,cf,gc,Ms,c,reach):
    """upper and lower half of a limb that turns about its own length; cf: the next limb down, kept clear of the upper half in every turn"""
    z=j['split']; up=carve(smax(F,z-g.z,.5),g,cf,gc,Ms,c=c,reach=reach); return np.maximum(up,-necksweep(g,j,[R3(np.eye(3),j['c'])])),smax(F,g.z-(z-SG-.03-bed(g.h)),.5)
def after(a,b): A,B=np.eye(4),np.eye(4); A[:3],B[:3]=a,b; return (A@B)[:3]
def twists(j,hinge,sg,lo): return [after(R3(Tz(t),j['c']),m) for t in np.linspace(-j['turn'],j['turn'],13) for m in hinge_moves(hinge,sg,5.)[lo:]]
def twist_stub(j): c=j['c']; return along((c[0],c[1],j['split']-SG-1.2),c,j['stem'],j['stem'])
def b_leg(g): return rounded(body(g.x,g.h,g.z),g,lt).astype(np.float32)
TOE=R3(Tz(an['toeout']),an['c']); TOEI=inv(TOE)      # the foot is printed with its toes turned out; straightening it takes the studs out of their pockets
def foot_field(g):
    X,H,Z=[sum(TOEI[i,j]*a for j,a in enumerate((g.x,g.h,g.z)))+TOEI[i,3] for i in range(3)]; c=an['c']; f=smin(shape.foot(X,H,Z,c),smax(shape.leg(X,H,Z,False),Z-c[2]-5.,.5),1.2)
    f=np.maximum(f,(SOLE_Z-Z+H*math.tan(math.radians(SOLE)))*c_(SOLE)); x0=c[0]+c[1]*math.sin(math.radians(an['toeout'])); e=np.maximum(np.abs(g.x-x0)-2.9,0); u=np.maximum(1.-g.z,0); return smax(f,(.92*np.hypot(e,u)-g.h)*.735,.8).astype(np.float32)
CHEST=((96,10.3),(106,10.4),(109,10.9),(113,12.3),(117,13.3),(121,13.4)); PANEL=((74,2.2),(79,3.4),(84,5.),(88,7.2),(91,12.),(93,16.)); RIM=((74,9.),(87.,12.),(89.,15.6),(108,16.))
def roundcone(x,h,z,a,ra,b,rb):
    a,b=np.array(a,float),np.array(b,float); d=b-a; L=np.linalg.norm(d); d/=L; X,H,Z=x-a[0],h-a[1],z-a[2]; y=X*d[0]+H*d[1]+Z*d[2]; r=np.sqrt(np.maximum(X*X+H*H+Z*Z-y*y,0)); s=(ra-rb)/L; c=math.sqrt(1-s*s); k=-r*s+y*c
    return np.where(k<0,np.hypot(r,y)-ra,np.where(k>L*c,np.hypot(r,y-L)-rb,r*c+y*s-ra)).astype(np.float32)
# ---- outer shapes of the limbs, before their neighbours are cut away
def thigh_top(g,b):
    q=hip['c']; R=hip['R']; x,h,z=g.x,g.h,g.z; rho=np.hypot(h-q[1],z-q[2]); sp=sph(g,q,0)
    v=np.sqrt(x*x+1.)-1; drum=(rho-(R+1.6)+.36*v)/1.06              # centre panel of the pelvis, turned about the flex axis
    low=smax(roundcone(x,h,z,q,R,hip['cone'][:3],hip['cone'][3]),np.minimum(SG-drum,q[0]-.6-x),.5); low=np.minimum(low,smax(z-70,np.minimum(SG-drum,q[0]-.6-x),.5))      # the thigh below the joint, clear of the panel
    p=4.; bar=((np.maximum(x-q[0],0)/7.1)**p+(np.maximum(rho,.01)/R)**p)**(1/p)*R-R; bar=np.where(x>q[0],bar,sp-R); f=smin(bar,low,1.2)      # outwards the top is a barrel about the bending axis, so it fills its hollow at every bend
    f=f; f=smax(b,f,.7); return smax(f,(.2+.5*bed(h)-x).astype(np.float32),.9).astype(np.float32),drum
def fold(z): (x0,z0),(x1,z1)=sh['fold']; return x0+(np.clip(z,105,121)-z0)*(x1-x0)/(z1-z0)
ARMP=R3(Rh(AO),sh['c'])      # upright arm -> as printed
def arm_body(g):      # the limb and the round of the shoulder: one ball about the joint, so it fits its hollow in every position
    c=sh['c']; f=smax(rounded(shape.arm(g.x,g.h,g.z),g,at_),g.z-c[2]-1.,2.); return smin(f,smax(sph(g,c,sh['R']),(.6*np.maximum(np.hypot(g.x-c[0],g.z-c[2])-.5*sh['R'],0)-g.h)*.857,.5),2.2).astype(np.float32)
def arch(g,j,half,top):      # behind a neck the wall would end in a ragged film: open it as one clean arch, a little wider than the stem needs
    c=j['c']; D=c[2]-g.z; a=math.radians(half); f=smax(np.abs(g.x-c[0])*math.cos(a)-D*math.sin(a)-j['stem']-j.get('clear',.38)-.45,.9*j['r']-D,1.6); return smax(f,g.h-top,.6)
def head_surface(g,nk=nk):
    c=nk['c']; r=np.hypot(g.x-c[0],g.h-c[1]); r1=nk['rim']; a=c[2]-np.sqrt(nk['R']**2-np.minimum(r,r1)**2)+np.maximum(r-r1,0)*math.tan(math.radians(nk['rise'])); return (a-g.z)*np.sqrt(1-np.where(r<r1,np.minimum(r,r1)/nk['R'],0)**2)
def torso_low(g): c=wa['c']; return sph(g,c,wa['R'])-1.6*np.maximum(g.z-c[2]+5.,0)      # the round under the ribs, running out upwards
def stem(g,c,r,down=True): return np.maximum(np.hypot(g.x-c[0],g.h-c[1])-r,(g.z-c[2]) if down else (c[2]-g.z))
T0=time.time()
def log(*a): print(f'{time.time()-T0:5.0f}s',*a,flush=True)
def finish(nm,q,mirror=False):
    q=biggest(q.trim_by_plane((0,-1,0),.003).translate((0,.003,0)).simplify(.01)); log(nm,'vol %.0f'%q.volume(),'faces',q.num_tri(),'genus',q.genus()); return {nm+'_r':q,nm+'_l':q.mirror((1,0,0))} if mirror else {nm:q}
def leg(_=0):
    o={}
    # foot
    gf=G(-1,26,-.45,27,-.9,19); bf=foot_field(gf); gs=G(1.5,19,-.45,14.5,1,56); bs=b_leg(gs); gt=G(-.3,19,-.45,17,38,97); bt=b_leg(gt)
    sc=hinge_child(gs,bs,kn,1); sp=smax(sc,below(gs,an),.8); Ma=ankle_moves((-an['turn'],0,an['turn']))
    sp=ease(sp,gs,.5,np.clip((gs.h-.8)/.8,0,1)*np.clip((gs.z-13)/2,0,1)*np.clip((38-gs.z)/2,0,1))
    Ma+=ankle_moves((an['toeout'],)); ft=carve(bf,gf,sp,gs,[after(TOE,inv(m)) for m in Ma],c=an['c'],reach=22)
    q=tomesh(np.maximum(sp,-necksweep(gs,an,ankle_moves(n=12,rings=(0,.25,.5,.75,1.)))),gs); q=q-hinge_pins(kn,1)+(hinge_grip(kn,1)^tomesh(bs,gs)); q=q-cup(an); o.update(finish('shin',q,1))
    q=tomesh(ft,gf); q=q+ball(an)+stub(an,.9); o.update(finish('foot',q,1)); log('lower leg')
    tt,_=thigh_top(gt,bt); th=np.maximum(smax(tt,hinge_upper(gt,kn),.5),-sideslot(gt,hip,3,-hip['out'][1]-1.5)); th=carve(th,gt,sc,gs,hinge_moves(kn,1),c=kn['c'],reach=22)
    up,lo=split(np.maximum(th,-hinge_roof(gt,kn)),gt,lt,sc,gs,twists(lt,kn,1,16),kn['c'],30)
    o.update(finish('thigh',tomesh(up,gt)-cup(hip)-cup(lt),1)); o.update(finish('femur',tomesh(lo,gt)-hinge_grip(kn,0)+hinge_pins(kn,0)+ball(lt)+twist_stub(lt),1)); return o
def arm(_=0):
    o={}; g=G(5.5,26,-.45,13,60,136); a=arm_body(g); fa=hinge_child(g,a,el,-1); ua=smax(a,hinge_upper(g,el),.5); ua=smax(ua,-sideslot(g,sh,AO-sh['out'][0]-AO+2,-sh['out'][1]-1.5),.5); ua=carve(ua,g,fa,g,hinge_moves(el,-1),c=el['c'],reach=20)
    at=ARMP; X=sum(ARMP[0,j]*v for j,v in enumerate((g.x,g.h,g.z)))+ARMP[0,3]; ua=smax(ua,np.minimum(SLEEVE-X,3.4-g.h).astype(np.float32),.3); up,lo=split(np.maximum(ua,-hinge_roof(g,el)),g,at_,fa,g,twists(at_,el,-1,16),el['c'],22)
    o.update(finish('upper_arm',(tomesh(up,g)-cup(sh)-cup(at_)).transform(carried(at)),1)); o.update(finish('humerus',(tomesh(lo,g)-hinge_grip(el,0)+hinge_pins(el,0)+ball(at_)+twist_stub(at_)).transform(carried(at)),1))
    f=smin(fa,roundcone(g.x,g.h,g.z,wr['c'],wr['R'],(16.1,2.8,91.),2.9),2.); f=smax(np.where(g.z>el['c'][2]-9,fa,f),below(g,wr),.5)      # a cuff that holds the wrist's ball
    gw=G(8,30,-.45,8,56,84); hd=carve(hand_form(gw),gw,f,g,[inv(m) for m in wrist_moves(tuple(range(-180,180,30)),n=6)],c=wr['c'],reach=14)
    q=tomesh(np.maximum(f,-necksweep(g,wr,wrist_moves(n=12,rings=(0,.25,.5,.75,1.)))),g); q=q-hinge_pins(el,1)+(hinge_grip(el,1))-cup(wr); o.update(finish('forearm',q.transform(carried(at)),1))
    q=tomesh(hd,gw)+ball(wr)+stub(wr,2.2); o.update(finish('hand',q.transform(carried(at)),1)); return o
# a flat open hand, palm up as the figure lies on its back: dx towards the thumb side and z of the knuckle, length, slant, radius
FINGERS=dict(index=(3.35,71.,6.9,4.,1.02),middle=(1.1,71.3,8.0,1.,1.07),ring=(-1.15,71.,7.2,-2.,1.02),little=(-3.3,70.3,5.6,-5.5,.92))
THUMB=((1.8,75.6,1.6),(4.8,72.6,1.35),(6.0,68.6,1.05))
def hand_form(g):
    cx=wr['c'][0]; P=lambda dx,h,z:(cx+dx,h,z); f=roundcone(g.x,g.h,g.z,P(0,2.45,76.6),2.95,P(0,1.8,72.6),1.8)
    for dx,z,L,a,r in FINGERS.values(): f=smin(f,roundcone(g.x,g.h,g.z,P(dx*.5,1.5,75.4),1.55,P(dx,1.02,z),r+.12),1.3)      # the palm
    (x0,z0,r0),(x1,z1,r1),(x2,z2,r2)=THUMB; f=smin(f,roundcone(g.x,g.h,g.z,P(x0,1.6,z0),r0,P(x1,1.3,z1),r1),1.2); f=smin(f,roundcone(g.x,g.h,g.z,P(x1,1.3,z1),r1,P(x2,.9,z2),r2),.6)
    for dx,z,L,a,r in FINGERS.values(): t=math.radians(a); e=r*.9; l=L-e; f=smin(f,roundcone(g.x,g.h,g.z,P(dx,.8*r,z),r,P(dx+l*math.sin(t),.74*e,z-l*math.cos(t)),e),.3)
    return f
def below(g,j): c=j['c']; return np.where(g.z<c[2],sph(g,c,j['R']),np.maximum((np.hypot(g.x-c[0],g.h-c[1])-j['R']-.8*(g.z-c[2]))/1.28,-9)).astype(np.float32)
def stub(j,d): c=j['c']; z=c[2]-j['R']-d; a,b=j['stem'],j.get('deep',j['stem']); return M.cylinder(c[2]-z,a,a,96).scale((1,b/a,1)).translate((c[0],-c[1],z))
def carried(A): F=np.diag([1,-1,1.]); return np.c_[F@A[:,:3]@F,F@A[:,3]]      # (x,h,z) placement -> (x,-h,z)
def mirror_full(f,g): # field given for x>=0 (grid starts just left of 0) -> full width
    k=int(round(-g.o[0]/g.S)); F=np.concatenate([f[:k:-1],f[k:]],0); q=type('g',(),{})(); q.S=g.S; q.o=np.array([-(f.shape[0]-1-k)*g.S,g.o[1],g.o[2]]); q.n=list(F.shape); q.h=g.h; return F,q
def core(_=0):
    o={}; cw,cn=wa['c'],nk['c']
    gh=G(-.75,9,-.45,23,129,153); bh=shape.head(gh.x,gh.h,gh.z); hd=smax(bh,head_surface(gh),2.2); vz=((np.abs(gh.x)/5.1)**2.8+(np.abs(gh.z-143.6)/5.3)**2.8)**(1/2.8)*5.1-5.1; hd=smax(hd,np.minimum(-np.maximum(vz,9-gh.h),bh+.5),.25);
    gt=G(-.75,24,-.45,20,94,147); bt=body(gt.x,gt.h,gt.z); c=sh['c']
    arm_=sph(gt,c,sh['R']); t=smax(bt,torso_low(gt),.5); shell=t
    t=smax(t,SG-arm_,.3); t=smax(t,SG+.06-head_surface(gt),.5); log('torso fields')
    # arms: every swing with every spread
    ga=G(5.5,26,-.45,13,100,136); aa=arm_body(ga); Ms=[R3(Fx(s)@Rh(p),c) for s in np.arange(sh['swing'][0],sh['swing'][1]+1,6) for p in np.arange(sh['out'][0],sh['out'][1]+1,5)]
    t=carve(t,gt,aa,ga,Ms,Mp=ARMP,c=c,reach=27); log('arms swept',len(Ms))
    HF,gH=mirror_full(hd,gh); t=carve(t,gt,HF,gH,leans(nk,8,range(-80,81,20)),gap=SG+.06,c=cn,reach=24); log('head swept')
    pass
    t=ease(t,gt,.45,np.clip((gt.h-1.5)/1.,0,1))
    t=smax(t,(gt.z-137.+.24*gt.x)*.98,1.6)     # the yoke slopes to the shoulders
    hd=ease(np.maximum(hd,-necksweep(gh,nk,True)),gh,.4,np.clip((137.-gh.z)/2,0,1)*np.clip((9-gh.h)/2,0,1)); hd=smax(hd,-arch(gh,nk,17,2.6),.4); q=tomesh(hd,gh,both=True)-cup(nk); o.update(finish('head',q))
    t=ease(np.maximum(t,-necksweep(gt,wa,True)),gt,.45,np.clip((110-gt.z)/2,0,1)*np.clip((gt.h-.2)/.5,0,1)); t=smax(t,-arch(gt,wa,20,5.2),.5); t=ease(t,gt,.8,np.clip((gt.z-130.5)/2,0,1)*np.clip(gt.h-1,0,1))
    q=tomesh(t,gt,both=True)-cup(wa); a=sideaxle(sh)+ball(sh); ne=along((0,cn[1],cn[2]-nk['R']-3),(0,cn[1],cn[2]),nk['stem'],nk['stem'])+ball(nk); q=q+a+a.mirror((1,0,0))+ne; o.update(finish('torso',q))
    # pelvis: everything above the thighs and under the waist seam
    gp=G(-.75,18.5,-.45,17,74,cw[2]-.5); bp=body(gp.x,gp.h,gp.z); gk=G(-.3,18.5,-.45,17,66,97); bk=b_leg(gk); th,_=thigh_top(gk,bk); _,drum=thigh_top(gp,bp); qh=hip['c']
    p=smax(bp,smin(qh[2]-gp.z,drum,.3),.5); Ms=[R3(Fx(f)@Rh(a),qh) for f in np.r_[np.arange(hip['flex'][0],hip['flex'][1],2.5),hip['flex'][1]] for a in np.linspace(0,hip_out_max(f),19)]
    w=np.interp(gp.z,(74,80,84,97),(1.,2.2,1.5,1.5)); p=smin(p,np.maximum(np.maximum(np.abs(gp.x)-w-.35*gp.h,gp.h-4),np.maximum(79.5-.4*gp.h-gp.z,gp.z-94)).astype(np.float32),.6)      # a keel down the midline carries the axle from the bed up (the sacrum's line)
    p=carve(p,gp,th,gk,Ms,c=qh,reach=24); log('hips swept',len(Ms))
    TF,gT=mirror_full(shell,gt); p=carve(p,gp,TF,gT,leans(wa,8,range(-45,46,15)),c=cw,reach=20); p=smax(p,gp.z-108.2,.5); p=smax(p,np.where(gp.z<96,gp.h-np.interp(gp.z,(74,80,86,92,96),(10.2,11.8,12.9,13.8,15.4)),-9).astype(np.float32),1.5); p=smax(p,(np.abs(gp.x)-np.interp(gp.z,*zip(*RIM))).astype(np.float32),1.); log('waist swept')
    p=smax(p,np.where(gp.h>6,(np.abs(gp.x)-np.interp(gp.z,*zip(*PANEL)))*.9,-9).astype(np.float32),.8)      # front panel: one calm V
    p=smax(p,np.where(gp.z<85,np.abs(gp.x)-np.interp(gp.z,(74,78,82,85),(1.6,2.5,3.2,4.4)),-9).astype(np.float32),.6)     # no thin wings under the hips
    p=ease(p,gp,.55,np.clip((gp.h-.2)/.6,0,1)); p=ease(p,gp,.9,np.clip((4-gp.h)/1,0,1)*np.clip((gp.z-88)/1,0,1)*np.clip((97-gp.z)/2,0,1))
    q=tomesh(p,gp,both=True); a=sideaxle(hip)+ball(hip); ze=cw[2]-wa['R']+1.; ne=along((0,cw[1]+1.6,ze-6.),(0,cw[1],ze+1.2),2.,wa['stem'])+along((0,cw[1],ze),(0,cw[1],cw[2]),wa['stem'],wa['stem'])+ball(wa); q=q+a+a.mirror((1,0,0))+ne; o.update(finish('pelvis',q)); return o
def stemd(x,y,j):      # outside distance to a round or oval stem
    a,b=j['stem'],j.get('deep',j['stem'])
    if a==b: return np.hypot(x,y)-a
    k=np.hypot(x/a,y/b); return k*(k-1)/np.maximum(np.hypot(x/a**2,y/b**2),1e-6)
def necksweep(g,j,moves=True):   # mouth of the cup: the stem in every lean, seen from the cup's own part (moves: placements of the stem's part)
    c=j['c']; act=np.hypot(np.hypot(np.broadcast_to(g.x,g.n)-c[0],g.h-c[1]),g.z-c[2])<15; P=g.pts(act); v=np.full(len(P),9.,np.float32)
    for m in leans(j,12) if moves is True else [inv(m) for m in moves]: q=P@m[:,:3].T+m[:,3]; v=np.minimum(v,np.maximum(stemd(q[:,0]-c[0],q[:,1]-c[1],j)-j.get('clear',.38),q[:,2]-c[2]))
    o=np.full(g.n,9.,np.float32); o[act]=v; return o
def build():
    from multiprocessing import Pool
    with Pool(3) as p: rs=[p.apply_async(run,(n,)) for n in('leg','arm','core')]; R={}; [R.update(r.get()) for r in rs]
    return R
def run(n): os.environ['OMP_NUM_THREADS']='2'; q=globals()[n](); return {k:(tm(v).vertices,tm(v).faces) for k,v in q.items()}
if __name__=='__main__':
    only=sys.argv[1:]; R=pickle.load(open(FIG,'rb')) if only and os.path.exists(FIG) else {}
    if only: [R.update(run(n)) for n in only]
    else: R=build()
    pickle.dump(R,open(FIG,'wb')); log('done',len(R))

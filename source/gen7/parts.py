from mk import *; from nurbs import Tube,Blob
import pickle
hip,kn,an,sh,el,nk,wa,wr,at_,lt=[J[k] for k in('hip','knee','ankle','shoulder','elbow','neck','waist','wrist','armtwist','legtwist')]
SOLE_Z=.3; SLEEVE=12.2     # the sleeve's bed side ends here, before it gets paper thin
FOOT=dict(z=8.,long=.6,wide=.10,out=0.)      # toes a little longer and broader; the whole foot is printed toes out
ARMH=.5      # the arm lies this much higher, so that its back is round too
def footwarp(x,h,z):      # where a point of the finished foot comes from in the outer form
    x,h,z=[a.astype(np.float32) for a in np.broadcast_arrays(x,h,z)]; w=fade((FOOT['z']-z)/3.5); q=fade((h-5)/12); cx=an['c'][0]
    X=cx+(x-cx-math.tan(math.radians(FOOT['out']))*np.maximum(h-5,0)*w)/(1+FOOT['wide']*q*w); H=h-FOOT['long']*fade((h-7)/15)*w; return X,H,z
def rounded(f,g,j):      # the limb turns round where it is split across, so that it still matches after a twist
    (ch,R),c=j['round'],j['c']; cyl=np.hypot(g.x-c[0],g.h-ch)-R; cyl=smax(cyl,((.9*(np.abs(g.x-c[0])-.5*R)-g.h)*.72),1.); w=np.exp(-np.maximum(np.abs(g.z-j['split'])-1.2,0)**2/(2*(.5*R)**2)).astype(np.float32); f=f+w*(cyl-f)
    q=j['r']+SG; boss=smax(sph(g,c,q+1.2),((.9*(np.abs(g.x-c[0])-.72*q)-g.h)*.72),.6); return smin(f,boss,1.2)      # enough flesh round the ball, at the back too
def split(F,g,j,cf,gc,Ms,c,reach):
    """upper and lower half of a limb that turns about its own length; cf: the next limb down, kept clear of the upper half in every turn"""
    z=j['split']; up=carve(smax(F,z-g.z,.5),g,cf,gc,Ms,c=c,reach=reach); return np.maximum(up,-necksweep(g,j,[R3(np.eye(3),j['c'])])),smax(F,g.z-(z-SG-.03-bed(g.h)),.5)
def after(a,b): A,B=np.eye(4),np.eye(4); A[:3],B[:3]=a,b; return (A@B)[:3]
def twists(j,hinge,sg,lo): return [after(R3(Tz(t),j['c']),m) for t in np.linspace(-j['turn'],j['turn'],13) for m in hinge_moves(hinge,sg,5.)[lo:]]
def twist_stub(j): c=j['c']; return along((c[0],c[1],j['split']-SG-1.2),c,j['stem'],j['stem'])
def b_leg(g,foot=False):
    b=body(g.x,g.h,g.z)
    if foot: T=R3(Tz(-an['toeout']),an['c']); b=body(*footwarp(*[T[i,0]*g.x+T[i,1]*g.h+T[i,2]*g.z+T[i,3] for i in range(3)]))
    elif g.o[2]<FOOT['z']: k=int((FOOT['z']-g.o[2])/g.S)+1; b[:,:,:k]=body(*footwarp(g.x,g.h,g.z[:,:,:k]))
    # bony landmarks, and room for the hinges: kneecap, ankle bones, greater trochanter
    for (X,H,Z),A,s in(((9.1,4.5,8.5),.9,(9.,8.,4.)),((15.,5.,83.),.4,(6.,7.,8.))): b=b-A*np.exp(-(((g.x-X)/s[0])**2+((g.h-H)/s[1])**2+((g.z-Z)/s[2])**2)/2).astype(np.float32)
    if foot: b=b-.2*np.exp(-((g.z-9.)/2.6)**2/2).astype(np.float32)
    b=rounded(b,g,lt).astype(np.float32); return cap(b,g,'foot') if foot else skin(b,g,'leg')
CHEST=((96,11.),(104,10.8),(108,10.9),(112,12.),(115.5,12.9),(121,13.4)); PANEL=((75,1.5),(79,1.6),(85,1.7),(88,1.9),(90.5,3.6),(92.5,11.),(95,17.)); RIM=((92,16.),(96,14.6),(100,12.8),(104,11.2),(110,11.2))
def roundcone(x,h,z,a,ra,b,rb):
    a,b=np.array(a,float),np.array(b,float); d=b-a; L=np.linalg.norm(d); d/=L; X,H,Z=x-a[0],h-a[1],z-a[2]; y=X*d[0]+H*d[1]+Z*d[2]; r=np.sqrt(np.maximum(X*X+H*H+Z*Z-y*y,0)); s=(ra-rb)/L; c=math.sqrt(1-s*s); k=-r*s+y*c
    return np.where(k<0,np.hypot(r,y)-ra,np.where(k>L*c,np.hypot(r,y-L)-rb,r*c+y*s-ra)).astype(np.float32)
# ---- outer shapes of the limbs, before their neighbours are cut away
HIPTOP=(9.2,10.2,1.9); HUB=(7.5,125.,45.)
def thigh_top(g,b):
    # a second ball (RT), a little outwards and forwards of the joint, fills the hip up to the pelvis's edge, so that only a thin line is left there; inside, a panel of the pelvis (round about the flex axis, radius RP) fills the groin.
    q=hip['c']; RT,RP,RO=HIPTOP; x,h,z=g.x,g.h,g.z; dx,dz=x-q[0],z-q[2]; rho=np.hypot(h-q[1],dz); v=np.sqrt(x*x+1.)-1
    th=np.degrees(np.arctan2(dz,h-q[1])); th=np.where(th>95,th-360,th); w=np.clip((th+HUB[1])/(HUB[1]-HUB[2]),0,1); w=w*w*(3-2*w); drum=(rho-(HUB[0]+(RP-HUB[0])*w)+.36*v)/(1.06+.25*4*w*(1-w))      # underneath, the thighs close up to the small hub; in front they stay clear of what the pelvis needs when they bend
    sp=sph(g,q,0); inn=np.minimum(SG-drum,q[0]-.6-x) if CUT else np.float32(-9.)
    top=sph(g,(q[0]+RO,q[1]+1.5,q[2]+.3),RT); low=smax(roundcone(x,h,z,q,hip['R'],hip['cone'][:3],hip['cone'][3]),inn,1.2); low=np.minimum(low,smax(z-70,inn,1.2)); low=smin(low,smax(sph(g,(9.,6.4,78.5),9.4),inn,1.2),2.5)
    f=smin(smin(sp-hip['R'],top,1.),low,2.); f=smax(smax(b,f,1.),np.where(z>58,2.2-.02*(z-62)-x,-9).astype(np.float32),1.5); f=skin(calm(f,g,1.7,61.5,93,8.,8.),g,'leg'); f=cap(f,g,'hip',-inn) if CUT else f; return smax(f,(.2+.5*bed(h)-x).astype(np.float32),.9).astype(np.float32),drum
def backed(f,g,c,w,hold=0):      # keeps the underside round: flat only within w of the middle line c, rising on both sides; hold lets go of it
    q=np.maximum(np.abs(g.x-c)-w,0); return smax(f,((.56*q+.044*np.minimum(q,5.)**2-g.h-.3)*.8-9*hold).astype(np.float32),1.)
def fold(z): (x0,z0),(x1,z1)=sh['fold']; return x0+(np.clip(z,105,121)-z0)*(x1-x0)/(z1-z0)
# ---- the outer skin of leg, arm and trunk is one NURBS surface each (nurbs.py), fitted once to the form made here and then used by every part that shows a piece of it
RAW=False; CUT=True
def skin(f,g,nm):
    if RAW: return f
    t=tube(nm); f=t.put(f,g,*t.fades)
    if nm in SINK: a,b,r,d=SINK[nm]; f=f-(d*fade((g.z-a)/r)*fade((b-g.z)/r)*fade((3.-g.h)/3.)).astype(np.float32)
    return f
SINK=dict(arm=(90,113,4.,.6),leg=(38,60,5.,.45))      # round elbow and knee the underside goes down to the bed, so that no part of the hinge starts in the air
def tube(nm):
    global RAW,CUT
    p=WORK+'nurbs_'+nm+'.pkl'
    if nm in TUBES: return TUBES[nm]
    RAW=True; lo=.3
    if nm=='leg': g=G(-3,23,-4.5,24,5,95,lo); t=Tube(thigh_top(g,b_leg(g))[0],g,7,93,8.7,6.,nu=28,pitch=4.,lam=2e-4); t.fades=(2.5,7.)
    if nm=='arm': g=G(7,26,-3,13,66,128,lo); t=Tube(arm_all(g),g,82,121,15.5,3.6,nu=28,pitch=4.,lam=2e-4,rmax=9.); t.fades=(6.,7.)
    if nm=='trunk': g=G(-20,20,-3,20,84,118,lo); t=Tube(smax(body(g.x,g.h,g.z),np.abs(g.x)-curve(g.z,CHEST)-WIDE*fade((107-g.z)/18),1.2),g,86,115,0.,6.5,nu=36,pitch=3.5,lam=2e-5,rmax=19.); t.fades=(5.,6.)
    RAW=False; CUT=True; TUBES[nm]=t; return t
TUBES={}; WIDE=5.
# ---- the rounded ends are one NURBS surface each too: head, chest with neck, shoulder, top of the thigh, foot, hand
def nook(x,h,z): return fade((5.-h)/3)*fade((np.abs(x)-4.)/3)*fade((z-111)/4)*fade((129-z)/4)
def far(x,h,z,R=0.): c=sh['c']; return np.sqrt((np.abs(x)-c[0])**2+(h-c[1])**2+(z-c[2])**2)-sh['R']-R
def upright(x,h,z): return [ARMP[i,0]*x+ARMP[i,1]*h+ARMP[i,2]*z+ARMP[i,3] for i in range(3)]
def cap(f,g,nm,inn=None):
    if RAW: return f
    b=blob(nm); return b.put(f,g,capw(g,nm,inn))
def capw(g,nm,inn=None):
    z=g.z
    if nm=='head': w=fade((z-139)/3)
    if nm=='foot': w=fade((19-z)/4)
    if nm=='hand': w=fade((82-z)/3)
    if nm=='hip': w=fade((z-82)/5)*(fade((inn-1.)/2.5) if inn is not None else fade((g.x-hip['c'][0])/2))
    if nm=='chest': w=fade((z-104)/6)*np.where(z<sh['c'][2]+5,fade((far(g.x,g.h,z)+3.)/2.5),1)*(1-nook(g.x,g.h,z))      # the narrow strip behind the armpit keeps its own form: a corner that one smooth surface cannot follow
    if nm=='shoulder': X,_,Z=upright(g.x,g.h,z); w=fade((z-112)/6)*(1-(1-fade((X-fold(Z)+1.)/1.2))*(1-fade((Z-sh['c'][2]-.5)/3)))
    return w
def blob(nm):
    global RAW,CUT
    if nm in TUBES: return TUBES[nm]
    RAW=True; CUT=False; lo=.3; up,dn,bk=(0,0,1),(0,0,-1),(0,-1,.1)
    if nm=='head': g=G(-9.6,9.6,-3,23,134,165,lo); b=Blob(skull(g),g,(0,9.5,151.5),(7,9.5,9.5),(0,-.5,-1),bk,nu=48,nv=32,lam=3e-3,ok=lambda x,h,z:(h>-2)&(z>140))
    if nm=='foot': g=G(0,24,-3,31,-3,20,lo); b=Blob(b_leg(g,True),g,(9.6,8.,3.),(4.5,10,5.),(0,-.35,1),(0,.1,-1),nu=56,nv=36,lam=3e-3,ok=lambda x,h,z:(h>-2)&(z<17)&(z>-2))
    if nm=='hand': g=G(6,26,-2,9,56,88,.2); b=Blob(hand_form(g),g,(15.9,1.,71.),(4.5,1.6,8.),(0,.15,1),(0,-1,.15),nu=76,nv=52,lam=3e-4,ok=lambda x,h,z:(h>-.6))
    if nm=='chest': g=G(-20,20,-3,21,98,153,lo); b=Blob(smax(chest(g,body(g.x,g.h,g.z)),np.abs(g.x)-curve(g.z,CHEST)-2.,1.2),g,(0,6.,126.),(11,8,25.),up,dn,nu=64,nv=56,lam=2e-2,ok=lambda x,h,z:(h>-2)&(z>104)&(z<147.5)&(np.abs(x)<np.interp(z,*zip(*CHEST))+.3)&((far(x,h,z)>-3)|(z>sh['c'][2]+5))&(nook(x,h,z)<.5))
    if nm=='shoulder': g=G(5,27,-3,14,100,140,lo); b=Blob(arm_body(g),g,(14.,4.7,124.),(6,6,10.),dn,(-1,-.5,0),nu=48,nv=34,lam=3e-3,ok=lambda x,h,z:(h>-2)&(z>110)&((upright(x,h,z)[0]>fold(upright(x,h,z)[2])-.4)|(upright(x,h,z)[2]>sh['c'][2]-.5)))
    if nm=='hip':
        g=G(-3,23,-4.5,20,66,100,lo); f=thigh_top(g,b_leg(g))[0]; q=hip['c']
        b=Blob(f,g,(9.5,6.,82.),(8,8,10.),dn,(-1,-.6,0),nu=48,nv=34,lam=3e-3,ok=lambda x,h,z:(h>-2)&(z>77)&(x>q[0]-.6-.3*(z<q[2])*6))
    if nm=='cuff': g=G(7,25,-3,11,70,98,.25); CUT=True; a=arm_all(g); b=Blob(smax(a,taper(g,wr),.8),g,(15.55,3.1,83.5),(4,4,7.),up,(0,-.3,-1),nu=44,nv=34,lam=3e-4,ok=lambda x,h,z:(h>-2)&(z<92))
    RAW=False; CUT=True; TUBES[nm]=b; return b
ARMP=R3(Rh(AO),sh['c'])      # upright arm -> as printed
def arm_body(g):
    P=[sum(ARMP[i,j]*a for j,a in enumerate((g.x,g.h,g.z)))+ARMP[i,3] for i in range(3)]; b=body(P[0],P[1]-ARMH*fade((126-g.z)/12),P[2]); X,Z=P[0],P[2]; c=sh['c']; b=smin(b,roundcone(g.x,g.h,g.z,(15.6,3.5,108.),3.9,(15.6,3.4,93.),3.7),1.)      # the piece over the elbow rests on the bed too
    cone=np.where(g.z<117,np.abs(g.x-15.6)-5.3-.25*np.maximum(g.z-108,0),-9).astype(np.float32)
    f=smax(rounded(smax(b,cone,.8),g,at_),pit(g,X,Z),.5)
    q=np.maximum(np.hypot(np.maximum(np.abs(g.x-curve(g.z,((60,15.5),(100,15.6),(116,15.1),(128,13.2)),2.))-curve(g.z,((60,1.7),(91,1.9),(96,3.5),(107,3.5),(112,2.4),(122,3.),(136,3.)),1.5),0),np.maximum(g.z-131,0)),0); f=smax(f,(.56*q+.044*np.minimum(q,5.)**2-g.h-np.interp(g.z,(92,97,111,113),(0,.5,.5,0)))*.8,1.)      # round at the back
    q=roundcone(g.x,g.h,g.z,(c[0]+.5,c[1]+.1,c[2]-.1),6.6,(15.0,4.4,116.),4.6)      # flesh round the ball of the shoulder, running out down the arm
    q=smax(smax(q,sph(g,c,sh['R']-.02)-4*np.maximum(c[2]-2-g.z,0),.5),(.6*np.maximum(np.hypot(g.x-c[0],np.maximum(g.z-c[2],0))-4.,0)-.4-g.h)*.86,.6); f=smin(f,q,1.6)
    f=backed(calm(f,g,1.5,84,127,6.,5.),g,15.5,curve(g.z,((60,1.7),(91,1.9),(96,3.3),(107,3.3),(112,2.3),(122,2.8),(136,2.8)),1.5),fade((g.z-122)/8))
    f=smax(f,(Z-134.9+.012*np.maximum(X-13.,0)**2).astype(np.float32),1.); f=smax(f,(sph(g,c,sh['R']-.1)-60*fade((c[2]+1.-Z)/11)*fade((X-fold(Z)+3.)/2.5)).astype(np.float32),1.5)      # the cap is a ball on top and runs out into the arm without an edge
    return smax(f,pit(g,X,Z),.3).astype(np.float32)
def pit(g,X,Z): c=sh['c']; return np.minimum(sph(g,c,sh['R']),np.maximum(fold(Z)+SG/2-X,Z-c[2])) if CUT else np.float32(-9.)      # where the shoulder's ball sits in the chest
def arm_all(g):      # upper arm and forearm in one
    a=arm_body(g); w=fade((el['c'][2]-5.-g.z)/7); af=a+w*(smin(a,roundcone(g.x,g.h,g.z,wr['c'],wr['R'],(15.7,3.4,92.),4.15),2.)-a)
    af=backed(calm(af,g,1.5,75,104,5.,4.5),g,15.6,curve(g.z,((70,6.),(78,4.),(84,2.7),(90,2.1),(95,2.8),(101,6.)),2.)); af=skin(af,g,'arm')
    if RAW: return af
    X,_,Z=upright(g.x,g.h,g.z); af=cap(af,g,'shoulder'); p_=pit(g,X,Z); w=fade((fold(Z)+2.5-X)/2.5); af=((1-w)*smax(af,p_,.3)+w*smax(af,p_,.9)).astype(np.float32)
    q=at_['r']+SG; return smin(af,smax(sph(g,at_['c'],q+1.2),((.9*(np.abs(g.x-at_['c'][0])-.72*q)-g.h)*.72),.6),1.2)      # flesh round the ball of the twist joint
def arch(g,j,half,top):      # behind a neck the wall would end in a ragged film: open it as one clean arch, a little wider than the stem needs
    c=j['c']; D=c[2]-g.z; a=math.radians(half); f=smax(np.abs(g.x-c[0])*math.cos(a)-D*math.sin(a)-j['stem']-j.get('clear',.38)-.45,.62*j['r']-D,1.6); return smax(f,g.h-top,.6)
def head_surface(g):
    c=nk['c']; r=np.hypot(g.x-c[0],g.h-c[1]); r1=nk['rim']; a=c[2]-np.sqrt(nk['R']**2-np.minimum(r,r1)**2)+np.maximum(r-r1,0)*math.tan(math.radians(nk['rise'])); return (a-g.z)*np.sqrt(1-np.where(r<r1,np.minimum(r,r1)/nk['R'],0)**2)
def torso_low(g): c=wa['c']; return np.where(g.z<c[2],sph(g,c,wa['R']),np.maximum((np.hypot(g.x-c[0],g.h-c[1])-wa['R']-.8*(g.z-c[2]))/1.28,-9))
def stem(g,c,r,down=True): return np.maximum(np.hypot(g.x-c[0],g.h-c[1])-r,(g.z-c[2]) if down else (c[2]-g.z))
T0=time.time()
def log(*a): print(f'{time.time()-T0:5.0f}s',*a,flush=True)
def finish(nm,q,mirror=False):
    q=biggest(q.trim_by_plane((0,-1,0),.003).translate((0,.003,0)).simplify(.01)); log(nm,'vol %.0f'%q.volume(),'faces',q.num_tri(),'genus',q.genus()); return {nm+'_r':q,nm+'_l':q.mirror((1,0,0))} if mirror else {nm:q}
def leg(_=0):
    o={}
    # foot
    gf=G(1.5,22,-.45,31,-.9,19); bf=b_leg(gf,True); gs=G(1.5,19,-.45,14.5,1,56); bs=b_leg(gs); gt=G(-.3,19,-.45,17,38,97); bt=b_leg(gt)
    sc=hinge_child(gs,bs,kn,1); sp=smax(sc,below(gs,an),.8); Ma=ankle_moves((-an['turn'],0,an['turn']))
    sp=ease(sp,gs,.5,np.clip((gs.h-.8)/.8,0,1)*np.clip((gs.z-13)/2,0,1)*np.clip((38-gs.z)/2,0,1))
    ft=carve(smax(bf,gf.z-an['c'][2]-5.,.5),gf,sp,gs,[inv(after(m,R3(Tz(-an['toeout']),an['c']))) for m in Ma],c=an['c'],reach=22); ft=ease(ft,gf,.35,np.clip((gf.z-5.)/1.5,0,1)*np.clip((gf.h-1.)/.8,0,1))
    q=tomesh(np.maximum(sp,-necksweep(gs,an,ankle_moves(n=12,rings=(0,.25,.5,.75,1.)))),gs); q=q-hinge_pins(kn,1)+(hinge_grip(kn,1)^tomesh(bs,gs)); q=q-cup(an); o.update(finish('shin',q,1))
    q=tomesh(np.maximum(ft,(SOLE_Z-gf.z+gf.h*math.tan(math.radians(SOLE)))*c_(SOLE)),gf); q=q+ball(an)+stub(an,.9); o.update(finish('foot',q,1)); log('lower leg')
    tt,_=thigh_top(gt,bt); th=np.maximum(smax(tt,hinge_upper(gt,kn),.5),-sideslot(gt,hip,3,-hip['out'][1]-1.5)); th=carve(th,gt,sc,gs,hinge_moves(kn,1),c=kn['c'],reach=22)
    up,lo=split(np.maximum(th,-hinge_roof(gt,kn)),gt,lt,sc,gs,twists(lt,kn,1,16),kn['c'],30)
    o.update(finish('thigh',tomesh(up,gt)-cup(hip)-cup(lt),1)); o.update(finish('femur',tomesh(lo,gt)-hinge_grip(kn,0)+hinge_pins(kn,0)+ball(lt)+twist_stub(lt),1)); return o
def arm(_=0):
    o={}; g=G(7,26,-.45,13,60,136); a=af=arm_all(g); fa=hinge_child(g,af,el,-1); ua=smax(a,hinge_upper(g,el),.5); ua=smax(ua,-sideslot(g,sh,AO-sh['out'][0]-AO+2,-sh['out'][1]-1.5),1.2); ua=carve(ua,g,fa,g,hinge_moves(el,-1),c=el['c'],reach=20); ua=smax(ua,-np.maximum(np.abs(g.x-el['c'][0])-el['wt']/2-SG,np.maximum(g.h-el['c'][1],g.z-el['c'][2])).astype(np.float32),.3)      # the round of the elbow fills its slot from front to back
    at=ARMP; X=sum(ARMP[0,j]*v for j,v in enumerate((g.x,g.h,g.z)))+ARMP[0,3]; ua=smax(ua,np.minimum(np.where(g.z>122,8.6,SLEEVE)-X,3.4-g.h).astype(np.float32),.3); up,lo=split(np.maximum(ua,-hinge_roof(g,el)),g,at_,fa,g,twists(at_,el,-1,16),el['c'],22)
    o.update(finish('upper_arm',(tomesh(up,g)-cup(sh)-cup(at_)).transform(carried(at)),1)); o.update(finish('humerus',(tomesh(lo,g)-hinge_grip(el,0)+hinge_pins(el,0)+ball(at_)+twist_stub(at_)).transform(carried(at)),1))
    f=smax(fa,taper(g,wr),.8)      # a cuff that holds the wrist's ball
    gw=G(8,30,-.45,8,56,84); hd=carve(smax(hand_form(gw),(gw.z-80.2).astype(np.float32),.7),gw,f,g,[inv(m) for m in wrist_moves(tuple(range(-180,180,30)),n=6)],c=wr['c'],reach=14); hd=ease(hd,gw,.25,np.clip((gw.z-77.)/1.5,0,1))      # no ragged thin lip
    q=tomesh(np.maximum(f,-necksweep(g,wr,wrist_moves(n=12,rings=(0,.25,.5,.75,1.)))),g); q=q-hinge_pins(el,1)+(hinge_grip(el,1))-cup(wr); o.update(finish('forearm',q.transform(carried(at)),1))
    q=tomesh(hd,gw)+ball(wr)+stub(wr,2.2); o.update(finish('hand',q.transform(carried(at)),1)); return o
# a flat open hand, palm up as the figure lies on its back: dx towards the thumb side and z of the knuckle, length, slant, radius
FINGERS=dict(index=(3.2,71.,7.4,-3.,1.08),middle=(1.08,71.3,7.8,-.5,1.12),ring=(-1.08,71.,7.2,1.,1.08),little=(-3.1,70.3,6.3,5.,1.))
THUMB=((1.8,75.6,1.7),(4.5,72.4,1.35),(5.5,69.4,1.1))
def taper(g,j):      # the forearm narrows without a step into the ball-shaped end at the wrist
    c=j['c']; d=np.maximum(g.z-c[2],0); return np.where(g.z<c[2],sph(g,c,j['R']),(np.hypot(g.x-c[0]-.02*d,g.h-c[1]-.1*d)-j['R']-.1*d-.013*d*d)/1.06).astype(np.float32)
def hand_form(g):
    cx=wr['c'][0]; P=lambda dx,h,z:(cx+dx,h,z); f=roundcone(g.x,g.h,g.z,P(0,2.65,80.),4.,P(0,2.3,75.5),2.75); f=smin(f,roundcone(g.x,g.h,g.z,P(0,2.4,76.),2.7,P(0,1.75,72.6),1.8),2.)      # the root of the hand wraps the forearm's round end
    for dx,z,L,a,r in FINGERS.values(): f=smin(f,roundcone(g.x,g.h,g.z,P(dx*.5,1.5,75.4),1.55,P(dx,1.02,z),r+.12),1.8)      # the palm
    for dx,z,L,a,r in FINGERS.values(): t=math.radians(a); e=r*.9; l=L-e; f=smin(f,roundcone(g.x,g.h,g.z,P(dx,.8*r,z),r,P(dx+l*math.sin(t),.74*e,z-l*math.cos(t)),e),1.1)      # the fingers lie together as one smooth shape; only shallow lines tell them apart
    f=smax(f,np.where(g.z<72,(np.hypot((g.x-cx)/4.45,(72-g.z)/8.7)-1)*4.2,-9).astype(np.float32),.9)      # one round outline
    (x0,z0,r0),(x1,z1,r1),(x2,z2,r2)=THUMB; f=smin(f,roundcone(g.x,g.h,g.z,P(x0,1.6,z0),r0,P(x1,1.3,z1),r1),2.2); f=smin(f,roundcone(g.x,g.h,g.z,P(x1,1.3,z1),r1,P(x2,.9,z2),r2),1.3)
    F=list(FINGERS.values())
    for (dx,z,L,a,r),(dy,y,K,b,q) in zip(F,F[1:]):
        u=np.clip((z-.6-g.z)/5.,0,1); m=cx+(dx+dy)/2+(math.sin(math.radians(a))+math.sin(math.radians(b)))/2*np.maximum(z-g.z,0); f=smax(f,(.48*np.minimum(3*u,1)-g.h-np.maximum(np.abs(g.x-m)-.05,0)*.9).astype(np.float32)*.8,.15)
    return cap(calm(f,g,.4,40,100,1.,2.),g,'hand')
def below(g,j): c=j['c']; return np.where(g.z<c[2],sph(g,c,j['R']),np.maximum((np.hypot(g.x-c[0],g.h-c[1])-j['R']-.8*(g.z-c[2]))/1.28,-9)).astype(np.float32)
def stub(j,d): c=j['c']; z=c[2]-j['R']-d; a,b=j['stem'],j.get('deep',j['stem']); return M.cylinder(c[2]-z,a,a,96).scale((1,b/a,1)).translate((c[0],-c[1],z))
def carried(A): F=np.diag([1,-1,1.]); return np.c_[F@A[:,:3]@F,F@A[:,3]]      # (x,h,z) placement -> (x,-h,z)
def mirror_full(f,g): # field given for x>=0 (grid starts just left of 0) -> full width
    k=int(round(-g.o[0]/g.S)); F=np.concatenate([f[:k:-1],f[k:]],0); q=type('g',(),{})(); q.S=g.S; q.o=np.array([-(f.shape[0]-1-k)*g.S,g.o[1],g.o[2]]); q.n=list(F.shape); q.h=g.h; return F,q
def chest(g,bt):
    cn=nk['c']
    bt=smin(bt,smax(np.maximum(np.hypot(g.x,g.h-cn[1])-5.2,122-g.z),(.6*np.maximum(np.abs(g.x)-2.6,0)-.3-g.h)*.86,.8).astype(np.float32),2.)      # the nape rises to the head
    bt=smin(bt,roundcone(g.x,g.h,g.z,(0,5.6,147.),4.9,(0,5.4,129.),5.2),3.)      # and the throat runs down to the chest in one line
    bt=backed(bt,g,0,curve(g.z,((110,30.),(120,14.),(126,7.),(132,4.),(138,2.6),(147,2.2)),2.)); bt=calm(bt,g,1.,120,151,5.,6.)
    bt=smax(bt,np.where(g.z>131,neckline(g),-9).astype(np.float32),.8)
    return cap(bt,g,'chest')
def neckline(g): c=nk['c']; t=np.maximum(145-g.z,0); return np.hypot(g.x,(g.h-c[1]-.5)*.86)-4.55-.00107*t**3.67
def skull(g): cn=nk['c']; b=body(g.x,g.h,g.z); return smin(b,smax(sph(g,cn,nk['r']+SG+1.45),(.56*np.maximum(np.hypot(g.x,np.maximum(g.z-cn[2],0))-3.9,0)-.5-g.h)*.87,.5),1.5)
def core(_=0):
    o={}; cw,cn=wa['c'],nk['c']
    gh=G(-.75,9,-.45,23,138,161); bh=cap(skull(gh),gh,'head'); hd=smax(bh,head_surface(gh),.5)
    gt=G(-.75,24,-.45,20,94,147); bt=chest(gt,skin(body(gt.x,gt.h,gt.z),gt,'trunk')); c=sh['c']
    arm_=np.minimum(sph(gt,c,sh['R']),np.maximum(fold(gt.z)+SG/2-gt.x,gt.z-c[2])); t=smax(bt,torso_low(gt),.8); shell=t
    t=smax(t,np.where(gt.z<122,gt.x-curve(gt.z,CHEST),-9).astype(np.float32),1.2); t=smax(t,np.where(gt.z<c[2]+20,SG-arm_,-9),.3); t=smax(t,SG+.06-head_surface(gt),.5); t=smax(t,np.where(gt.z>134,neckline(gt),-9).astype(np.float32),.8); log('torso fields')
    # arms: every swing with every spread
    ga=G(7,26,-.45,13,100,136); aa=arm_all(ga); Ms=[R3(Fx(s)@Rh(p),c) for s in np.arange(sh['swing'][0],sh['swing'][1]+1,6) for p in np.arange(sh['out'][0],sh['out'][1]+1,5)]
    t=carve(t,gt,aa,ga,Ms,Mp=ARMP,c=c,reach=27); log('arms swept',len(Ms))
    HF,gH=mirror_full(hd,gh); t=carve(t,gt,HF,gH,leans(nk,8,range(-80,81,20)),gap=SG+.06,c=cn,reach=24); log('head swept')
    t=smax(t,np.where(gt.z<137,(np.maximum(gt.x-np.interp(gt.z,(122,131),(7.4,8.)),0)*.95-gt.h-.2)*.72,-9).astype(np.float32),.6)     # the shoulder's back edge climbs outwards instead of hanging
    t=ease(t,gt,.45,np.clip((gt.h-1.5)/1.,0,1)); t=smax(t,np.where(gt.z<124,(np.maximum(gt.x-7.2,0)*1.05-gt.h-.5)*.7,-9).astype(np.float32),.6)      # no spikes behind the armpit
    hd=ease(np.maximum(hd,-necksweep(gh,nk,True)),gh,.4,np.clip((147-gh.z)/2,0,1)*np.clip((9-gh.h)/2,0,1)); q=tomesh(hd,gh,both=True)-cup(nk); o.update(finish('head',q))
    t=ease(np.maximum(t,-necksweep(gt,wa,True)),gt,.45,np.clip((113-gt.z)/2,0,1)*np.clip((gt.h-.2)/.5,0,1)); t=smax(t,-arch(gt,wa,12,4.6),.5)
    q=tomesh(t,gt,both=True); a=sideaxle(sh)+ball(sh); ne=along((0,cn[1],cn[2]-nk['R']-3),(0,cn[1],cn[2]),nk['stem']+.0,nk['stem'])+ball(nk); q=q+a+a.mirror((1,0,0))+ne-cup(wa); o.update(finish('torso',q))      # the waist's cup last: the shoulder axle passes close above it
    # pelvis: everything above the thighs and under the waist seam
    gp=G(-.75,18.5,-.45,17,74,cw[2]-.5); bp=skin(body(gp.x,gp.h,gp.z),gp,'trunk'); gk=G(-.3,18.5,-.45,17,66,97); bk=b_leg(gk); th,_=thigh_top(gk,bk); _,drum=thigh_top(gp,bp); qh=hip['c']
    p=smax(bp,smin(qh[2]-gp.z,drum,.3),.5); Ms=[R3(Fx(f)@Rh(a),qh) for f in np.r_[np.arange(hip['flex'][0],hip['flex'][1],2.5),hip['flex'][1]] for a in np.linspace(0,hip_out_max(f),19)]
    w=np.interp(gp.z,(74,80,84,97),(1.,2.2,1.5,1.5)); p=smin(p,np.maximum(np.maximum(np.abs(gp.x)-w-.35*gp.h,gp.h-4),np.maximum(79.5-.4*gp.h-gp.z,gp.z-94)).astype(np.float32),.6)      # a keel down the midline carries the axle from the bed up (the sacrum's line)
    p=carve(p,gp,th,gk,Ms,c=qh,reach=24); log('hips swept',len(Ms))
    p=ease(p,gp,.8,np.clip((gp.z-90)/3,0,1)*np.clip((106-gp.z)/3,0,1)); TF,gT=mirror_full(shell,gt); p=carve(p,gp,TF,gT,leans(wa,8,range(-45,46,15)),c=cw,reach=20); p=smax(p,gp.z-108.6,.6); p=smax(p,(np.abs(gp.x)-curve(gp.z,RIM)).astype(np.float32),.6); log('waist swept')
    p=smax(p,((np.abs(gp.x)-curve(gp.z,PANEL,.7))*.8-.9*np.maximum(8.5-gp.h,0)).astype(np.float32),.8)      # front panel: one calm V
    qz=np.clip((99-gp.z)/11,0,1); p=smax(p,np.where((gp.z<99)&((gp.h>qh[1])|(gp.z<qh[2])),np.hypot(gp.h-qh[1],gp.z-qh[2])-17.+10.6*qz*qz*(3-2*qz),-9).astype(np.float32),.8)      # under the belly a short V that ends round, close under the hip axle: nothing hangs between the legs when they open
    p=smax(p,np.where(gp.z<85,np.abs(gp.x)-np.interp(gp.z,(74,78,82,85),(1.6,2.5,3.2,4.4)),-9).astype(np.float32),.6)     # no thin wings under the hips
    p=ease(p,gp,.5,np.clip((gp.h-7)/2,0,1))
    # small of the back: flesh round the waist's stem, as high as the torso's real edge lets it
    gl=G(-.75,12,-.45,15,100,117); lu=smax(np.maximum(np.hypot(gl.x/1.45,gl.h-4.3)-4.6,np.maximum(103-gl.z,gl.z-115)),(.6*np.maximum(np.abs(gl.x)-3.5,0)-.3-gl.h)*.86,.8).astype(np.float32); TR,gR=mirror_full(t,gt)
    lu=carve(lu,gl,TR,gR,leans(wa,12,range(-45,46,15)),c=cw,reach=20); lu=ease(lu,gl,.5,np.ones(1)); log('small of the back')
    q=tomesh(p,gp,both=True)+biggest(tomesh(lu,gl,both=True)); a=sideaxle(hip)+ball(hip); ne=along((0,cw[1],cw[2]-wa['R']-1.3),(0,cw[1],cw[2]),wa['stem'],wa['stem'])+ball(wa); q=q+a+a.mirror((1,0,0))+ne; o.update(finish('pelvis',q)); return o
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

import math,json,sys,os
from lib import *
OUT=os.environ.get('OUT','/home/claude/cad-9f56/project')+'/'
def write(nm,s): open(OUT+nm+'.part.txt','w').write(s+'}\n')
def L3(w): return w
# ---- joints
HX=9.5
KN=Hinge(HX,4.7,44,5.8,7.9,13.2,6.2,4.0,1.9,6,True,stop=66,slack=4.2,bend=108)
AN=Hinge(HX,4.1,9.0,4.6,6.3,11.2,5.0,3.2,1.6,4.8,True,stop=66,slack=2.7,bend=60)
SX=17.0
EL=Hinge(SX,4.7,101.5,5.1,5.1,10.6,5.0,3.3,1.6,4,False,slack=3,bend=104)
HIP=dict(h=5.35,z=83,r=5.5,neck=5.8,R=7.3)
SH=dict(h=4.15,z=130.5,r=4.6,neck=4.8,R=6.4)
WA=dict(h=5.05,z=104,r=5.6,neck=6.2)
NK=dict(h=3.95,z=144.5,r=4.4,neck=5.0)
SEAM=.55; WZ=97.8      # waist seam
TOOTH=(-81,-150,4.6,7.1); EXT=16.0     # hip end stop: tooth sector on the pelvis, extension allowed
SOLE=2.0     # sole tilt, deg
S=dict(waist=1.0,chest=1.0)
exec(open(os.environ.get('VARIANT','/dev/null')).read())

# ---- thigh
hx,hh,hz=HX,HIP['h'],HIP['z']
s=head('Thigh')+sculpt([
 ball_((hx,hh,hz),(14.6,14.6,14.6)),
 limb([(hx,5.0,82.5),(hx+.2,5.5,76),(hx+.35,6.3,67.5),(hx+.2,6.4,60),(hx,6.0,51.5)],[(14.5,14.5,14),(14.6,14.8,12),(14.2,15.6,10),(12.9,14.2,9),(12.3,12.9,6)],1.2),
 limb([(hx-2.1,5.4,71.4),(hx-1.5,6.6,62),(hx-.3,6.2,52)],[(13.2,12.6,8),(12.6,12.6,10),(11,11,6)],2),
 KN.bevel_up(), KN.ball(5)],2.5,why='Thigh: one long smooth taper, with a round cap over the knee.')
s+=KN.upper()+cup('ball',hx,hh,hz,HIP['r'],'Hip',2.2,wide=.65)+swing('ball',hx,hh,hz,HIP['neck']+.4,45)
a0,a1,r0,r1=TOOTH
s+=f'''  // Pocket for the pelvis' tooth: its front wall stops the body from leaning back any further.
  sketch pocket_plan on yz(0) {{ room = {fan(hh,hz,a0+EXT,-205,'2.8 mm',f3(r1+.45)+' mm')} }}
  pocket = cut(pocket_plan, depth: {f3(4.35)} mm)
'''.replace('cut(pocket_plan, depth','cut(pocket_plan, from: -4.35 mm, depth')
s+=BED+fr('hip_r',hx,hh,hz,'[0, -1, 0]','[1, 0, 0]')+fr('hip_l',hx,hh,hz,'[0, 1, 0]','[1, 0, 0]')+fr('knee_r',hx,KN.h,KN.z,'[1, 0, 0]','[0, 0, 1]')+fr('knee_l',hx,KN.h,KN.z,'[-1, 0, 0]','[0, 0, 1]')
write('thigh',s)

# ---- shin
s=head('Shin')+sculpt([
 limb([(hx,5.9,36.5),(hx+.35,6.1,31),(hx+.1,5.2,21),(hx,4.6,15)],[(13,13,5),(13.2,13.4,8),(10,10.4,8),(9.2,9.6,5)]),
 KN.bevel_low(), AN.bevel_up(), AN.ball(4.5), KN.scoop()],2.5,why='Shin and calf, flowing into a cuff over the ankle.')
s+=f'  collar_top = cut(above: xy({f3(KN.z-4.2)} mm))\n'+KN.lower()+AN.upper()+BED
s+=fr('knee_r',hx,KN.h,KN.z,'[1, 0, 0]','[0, 0, 1]')+fr('knee_l',hx,KN.h,KN.z,'[-1, 0, 0]','[0, 0, 1]')+fr('ankle_r',hx,AN.h,AN.z,'[1, 0, 0]','[0, 0, 1]')+fr('ankle_l',hx,AN.h,AN.z,'[-1, 0, 0]','[0, 0, 1]')
write('shin',s)

# ---- foot
s=head('Foot')+sculpt([
 limb([(hx,5,4.4),(hx+.3,11,4.0)],[(11,10,10),(10.8,10,8.6)]),
 limb([(hx+.4,12,3.6),(hx+1.3,20,2.8),(hx+1.6,25.6,2.2)],[(10.8,9,7.6),(12.2,8,5.8),(10.4,5.6,4.2)],2.5),
 AN.bevel_low(), AN.scoop()],2.5,why='Foot with a long flat sole.')
t=math.tan(math.radians(SOLE))
s+=f'  collar_top = cut(above: xy({f3(AN.z-1.2)} mm))\n'+AN.lower()+BED+f'''  // Sole, tipped a little so that the body leans forward and its weight falls mid-foot.
  sketch sole_plan on yz(0) {{ under = polygon([[4 mm, -9 mm], [4 mm, {f3(-4*t)} mm], [-34 mm, {f3(34*t)} mm], [-34 mm, -9 mm]]) }}
  sole = cut(sole_plan, depth: 70 mm, both: true)
'''+fr('ankle_r',hx,AN.h,AN.z,'[1, 0, 0]','[0, 0, 1]')+fr('ankle_l',hx,AN.h,AN.z,'[-1, 0, 0]','[0, 0, 1]')
write('foot',s)

# ---- upper arm
sx,sh,sz=SX,SH['h'],SH['z']
s=head('Upper arm')+sculpt([
 ball_((sx,sh,sz),(2*SH['R'],)*3),
 limb([(sx,4.2,130),(sx+.1,4.6,124),(sx+.2,4.8,117),(sx,4.6,109)],[(12.6,12.6,12),(11,11.2,9),(9.9,10.4,8),(9.4,9.6,6)],1),
 EL.bevel_up(), EL.ball(4)],2.5,why='Round shoulder flowing into the upper arm.')
s+=EL.upper()+cup('ball',sx,sh,sz,SH['r'],'Shoulder',1.4)+swing('ball',sx,sh,sz,SH['neck'],82)+BED
s+=fr('shoulder_r',sx,sh,sz,'[0, -1, 0]','[1, 0, 0]')+fr('shoulder_l',sx,sh,sz,'[0, 1, 0]','[1, 0, 0]')+fr('elbow_r',sx,EL.h,EL.z,'[-1, 0, 0]','[0, 0, 1]')+fr('elbow_l',sx,EL.h,EL.z,'[1, 0, 0]','[0, 0, 1]')
write('upper_arm',s)

# ---- forearm + hand
fg=[]
for i,(h,l) in enumerate(((1.15,63.6),(2.95,62.2),(4.8,61.6),(6.6,62.6))):
    fg.append(limb([(sx-.5,h,70.5),(sx-.4,h,66.8),(sx-1.5,h,l)],[(2.9,2.0,3),(2.6,1.95,2.4),(2.1,1.8,2)],.35))
s=head('Forearm and hand')+sculpt([
 limb([(sx,4.7,96.5),(sx+.15,4.8,92),(sx,4.2,84),(sx-.1,3.6,79)],[(10.2,9.7,4),(10.3,10.2,6),(7.9,8,6),(5.6,6.8,4)]),
 EL.bevel_low(),
 limb([(sx-.2,3.8,77),(sx-.3,3.9,73.4),(sx-.4,3.9,71)],[(4.8,7,4),(4.2,8,5),(3.7,7.9,3)],2)]+fg+[
 limb([(sx-.9,6.4,76.4),(sx-2.0,8.4,72.4),(sx-2.4,8.9,68.6)],[(3,3,3),(2.6,2.7,2.8),(2,2.1,2.2)],1),
 EL.scoop()],2.2,.22,why='Forearm, slim strong wrist and a relaxed hand, palm to the thigh.')
s+=f'  collar_top = cut(above: xy({f3(EL.z-1.6)} mm))\n'+EL.lower()+BED+fr('elbow_r',sx,EL.h,EL.z,'[-1, 0, 0]','[0, 0, 1]')+fr('elbow_l',sx,EL.h,EL.z,'[1, 0, 0]','[0, 0, 1]')
write('forearm',s)

# ---- torso
c,w=S['chest'],S['waist']
s=head('Torso')+sculpt([
 limb([(0,6.1,98),(0,6.0,106),(0,6.3,116),(0,6.5,124.5),(0,6.0,130)],[(19.8*w,13.8,9),(18.6*w,13.3,8),(21.8*c,14.2,8),(23.8*c,14.4,8),(21*c,11.4,6)]),
 limb([(-9.6,4.8,130.6),(0,5.6,132.4),(9.6,4.8,130.6)],[(8,9.4,8.4),(9,10.6,7),(8,9.4,8.4)],2.5),
 limb([(0,4.6,134.5),(0,4.2,139.6)],[(10.4,9.4,5),(8.6,8.3,3)],3),
 cut_(ball_((sx,sh,sz),(2*SH['R']+.7,)*3),.8),cut_(ball_((-sx,sh,sz),(2*SH['R']+.7,)*3),.8),
 cut_(limb([(sx,sh,sz),(sx+2.2,4.6,112)],[13,11.2])),cut_(limb([(-sx,sh,sz),(-sx-2.2,4.6,112)],[13,11.2])),
 cut_(limb([(sx,24,sz),(sx,sh,sz),(sx,sh,sz+20)],[12.8,12.8,12.8])),cut_(limb([(-sx,24,sz),(-sx,sh,sz),(-sx,sh,sz+20)],[12.8,12.8,12.8])),
 ],3,.3,why='Chest and slim waist in one piece.')
s+=f'  waist_seam = cut(below: xy({f3(WZ)} mm))\n'
s+=ballj('shoulder_ball',sx,sh,sz,SH['r'])+neckx('shoulder_neck',sh,sz,[(3,0),(3,3.6),(8.8,3.6),(10,SH['neck']/2),(sx,SH['neck']/2),(sx,0)])
s+=f'  other_shoulder = mirror(shoulder_ball + {'shoulder_ball_ring + ' if GRIP else ''}shoulder_neck, across: yz)\n'
s+=cup('waist',0,WA['h'],WA['z'],WA['r'],'Waist',2.4)+mouth('waist',0,WA['h'],WA['z'],'d',46)
s+=ballj('head_ball',0,NK['h'],NK['z'],NK['r'])+necky('head_neck',NK['h'],0,[(0,130),(4,130),(4,138.6),(NK['neck']/2,140.6),(NK['neck']/2,NK['z']),(0,NK['z'])])
s+=BED+fr('print_bed',0,0,115,'[0, 1, 0]','[1, 0, 0]')+fr('waist',0,WA['h'],WA['z'])+fr('neck',0,NK['h'],NK['z'])+fr('shoulder_r',sx,sh,sz,'[-1, 0, 0]','[0, 0, 1]')+fr('shoulder_l',-sx,sh,sz,'[-1, 0, 0]','[0, 0, 1]')
write('torso',s)

# ---- pelvis
R=HIP['R']+.35
s=head('Pelvis')+sculpt([
 limb([(0,6.1,104),(0,6.1,97),(0,6.2,91.5),(0,5.9,86.5)],[(19,13.6,6),(20.6*w,13.9,6),(27.5,13.6,7),(30.5,12.6,7)]),
 yzslab([(-2,92),(12,92),(10.8,87),(9.4,82.5),(7.8,79),(5.6,75.4),(-2,75.2)],3.9,0,.9,3.5,corner=2),
 cut_(ball_((hx,hh,hz),(2*R,)*3),.7),cut_(ball_((-hx,hh,hz),(2*R,)*3),.7),
 cut_(limb([(hx+.3,hh,hz),(hx+.7,30,hz)],[2*R,15.5]),.7),cut_(limb([(-hx-.3,hh,hz),(-hx-.7,30,hz)],[2*R,15.5]),.7),
 'cut(slab(rect(20 mm, 60 mm), 60 mm, on: xz, at: [%s mm, -8 mm, 53 mm], pair: true), blend: 0.2 mm)'%f3(10+HX-R),
 ],3,.25,why='Hip block, nested between and over the round thighs.')
s+=f'''  waist_seam = cut(above: xy({f3(WZ-SEAM)} mm))
  crotch = cut(below: xy({f3(hz-r1-.2)} mm))
  // The front of the seam stays level and is the forward stop; behind it, room to lean back and sideways.
  sketch lean_plan on yz(0) {{ wedge = polygon([[-9.2 mm, {f3(WZ-SEAM)} mm], [2 mm, {f3(WZ-SEAM-11.2*math.tan(math.radians(13)))} mm], [2 mm, {f3(WZ+4)} mm], [-9.2 mm, {f3(WZ+4)} mm]]) }}
  lean = cut(lean_plan, depth: 60 mm, both: true)
'''
s+=ballj('waist_ball',0,WA['h'],WA['z'],WA['r'])+necky('waist_neck',WA['h'],0,[(0,90),(4.6,90.5),(4.6,95),(WA['neck']/2,97),(WA['neck']/2,WA['z']),(0,WA['z'])])
s+=ballj('hip_ball',hx,hh,hz,HIP['r'])+neckx('hip_neck',hh,hz,[(0,0),(0,3.2),(HX-R,3.2),(HX-R+.8,HIP['neck']/2),(hx,HIP['neck']/2),(hx,0)])
s+=f'''  // Tooth in the thigh's pocket: the end stop that holds the body up from behind.
  sketch tooth_plan on yz(0) {{ tooth = {fan(hh,hz,a0,a1,f3(r0)+' mm',f3(r1)+' mm')} }}
  tooth = extrude(tooth_plan, 3.7 mm)
  other_hip = mirror(hip_ball + {'hip_ball_ring + ' if GRIP else ''}hip_neck + tooth, across: yz)
'''
s+=BED+fr('waist',0,WA['h'],WA['z'])+fr('hip_r',hx,hh,hz,'[-1, 0, 0]','[0, 0, 1]')+fr('hip_l',-hx,hh,hz,'[-1, 0, 0]','[0, 0, 1]')
write('pelvis',s)

# ---- head
s=head('Head')+sculpt([
 limb([(0,8.5,152.2),(0,8.3,148.6)],[(14.2,17.2,15.6),(13.4,16.4,13)]),
 limb([(0,9.6,147.4),(0,10.4,143.2)],[(12,13.6,10),(8.2,11,8)],4),
 ball_((0,5.4,146.6),(12.4,10.6,11.4),2.5),
 limb([(0,16.1,150.5),(0,16.9,147.9)],[(1.4,1.2,3),(1.9,1.7,2)],3.2),
 cut_(yzslab([(-4,142),(8.2,141.6),(10.6,137),(-4,130)],40,0,1),1.2),
 ],2.5,.22,why='Quiet, smooth face.')
s+=cup('neck',0,NK['h'],NK['z'],NK['r'],'Neck',1.4)+mouth('neck',0,NK['h'],NK['z'],'d',44)
s+=f''''''+BED+fr('neck',0,NK['h'],NK['z'])
write('head',s)

open(OUT+'swing_center.part.txt','w').write("""partdown 3
part "Swing center" {
  mass 0 g
  // No body: just the center of a ball, so that swing and spread are two joints.
  frame axle = place(origin: [0, 0, 0], z: [-1, 0, 0], x: [0, 0, 1])
  frame side_r = place(origin: [0, 0, 0], z: [0, -1, 0], x: [1, 0, 0])
  frame side_l = place(origin: [0, 0, 0], z: [0, 1, 0], x: [-1, 0, 0])
}
""")
G='gap: gap, gap_z: gap_z, bite: bite'
A=f'''partdown 3
assembly "Print-in-place android" {{
  param gap = 0.25 mm in 0.15..0.45 mm "Joint clearance, sideways"
  param gap_z = 0.32 mm in 0.2..0.5 mm "Joint clearance, under roofs"
  param bite = 0.1 mm in 0..0.3 mm "How far the grip rings press"
  param arm_out = 7 deg in 5..12 deg "Arms out when printed"

  use torso = part("torso.part", {G})
  use pelvis = part("pelvis.part", {G})
  use head = part("head.part", {G})
'''
for sd,mi in(('r',''),('l',', mirror: yz')):
    A+=f'  use shoulder_{sd} = part("swing_center.part")\n  use hip_{sd} = part("swing_center.part")\n'
    for p in('upper_arm','forearm','thigh','shin','foot'): A+=f'  use {p}_{sd} = part("{p}.part", {G}{mi})\n'
A+='''
  joint waist = ball(torso.waist, pelvis.waist, same_way: true, limit: 12 deg)
  joint neck = ball(torso.neck, head.neck, same_way: true, limit: 14 deg)
'''
for sd,q in(('r',1),('l',-1)):
    side='right' if q>0 else 'left'
    A+=f'''
  joint {side}_shoulder_swing = revolute(torso.shoulder_{sd}, shoulder_{sd}.axle, same_way: true, limit: -170..170 deg)
  joint {side}_shoulder_out = revolute(shoulder_{sd}.side_{sd}, upper_arm_{sd}.shoulder_{sd}, same_way: true, limit: 2..80 deg, at: arm_out)
  joint {side}_elbow = revolute(upper_arm_{sd}.elbow_{sd}, forearm_{sd}.elbow_{sd}, same_way: true, limit: 0..110 deg)
  joint {side}_hip_swing = revolute(pelvis.hip_{sd}, hip_{sd}.axle, same_way: true, limit: -8..95 deg)
  joint {side}_hip_out = revolute(hip_{sd}.side_{sd}, thigh_{sd}.hip_{sd}, same_way: true, limit: 0..42 deg)
  joint {side}_knee = revolute(thigh_{sd}.knee_{sd}, shin_{sd}.knee_{sd}, same_way: true, limit: 0..112 deg)
  joint {side}_ankle = revolute(shin_{sd}.ankle_{sd}, foot_{sd}.ankle_{sd}, same_way: true, limit: 0..50 deg)
'''
A+='}\n'
open(OUT+'main.asm.txt','w').write(A)

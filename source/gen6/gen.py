"""Print-in-place mannequin: the smooth skins come from split.py as STL files; this file adds the joints with shared clearances."""
import math,json,sys,os,base64
from lib import *
OUT=os.environ.get('OUT','/home/claude/cad-9f56/project')+'/'
SK=os.environ.get('SKINS','/home/claude/cad-9f56/skins')+'/'
C=json.load(open(os.environ.get('CFG','/home/claude/mh/joints_cfg.json')))
def write(nm,s): open(OUT+nm+'.part.txt','w').write(s+'}\n')
def skin(nm,why):
    open(OUT+nm+'_skin.stl.txt','w').write(base64.b64encode(open(SK+nm+'.stl','rb').read()).decode())
    return f'  // {why}\n  skin = import("{nm}_skin.stl")\n'
def H(k):
    E=C[k]; c=E['c']; W=dict(knee=11.4,ankle=10.0,elbow=8.9)[k]
    return Hinge(c[0],c[1],c[2],E['eye'],E['R'],W,E['wt'],E['rc'],E['hc'],3,E['cap'],stop=E['stop'],slack=E['slack'],bend=E['bend'],root=E.get('root'))
KN,AN,EL=H('knee'),H('ankle'),H('elbow')
def cup2(nm,j,why,flat=2.1,wide=0,track=False,grip=GRIP):
    """cup for a ball: the ball stands on the bed on a short cone, so nothing hangs in the air and nothing has to be broken loose"""
    foot=j['foot']
    (cx,h,cz),r=j['c'],j['r']; q=nm; z=f'{f3(cz)} mm'; x=f'{f3(cx)} mm'; flat=round(.4*(r+.30),2)
    s=f'''
  // Cup for the hidden ball. Pointed roof, so it prints without support.
  param {q}_r = {f3(r)} mm in {f3(r-.4)}..{f3(r+.4)} mm "{why} ball radius"
  let {q}_h = {f3(h)} mm
  let {q}_c = {q}_r + gap
  let {q}_k = {q}_c * 0.70711
  let {q}_top = -{q}_h - {q}_c * 1.41421 + {f3(flat)} mm - (gap_z - gap)
'''
    roof=f'arc([-{q}_h - {q}_k, {z} + {q}_k], through: [-{q}_h - {q}_c * 0.38268, {z} + {q}_c * 0.92388]), line([{q}_top, {z} + {f3(flat)} mm]), line([{q}_top, {z}])'
    if foot is None:
        s+=f'''  let {q}_low = gap_z - gap + 0.02 mm
  sketch {q}_cup_plan on yz({x}) {{ half = path([-{q}_h + {q}_c + {q}_low, {z}], arc([-{q}_h + {q}_low, {z} + {q}_c], through: [-{q}_h + {q}_low + {q}_k, {z} + {q}_k]), line([-{q}_h, {z} + {q}_c]), {roof}) }}
'''
    else:
        s+=f'''  sketch {q}_cup_plan on yz({x}) {{ half = path([1 mm, {z}], line([1 mm, {z} + {f3(foot+.28)} mm + gap]), line([0, {z} + {f3(foot+.28)} mm + gap]), line([-{q}_h + {q}_k, {z} + {q}_k]), arc([-{q}_h, {z} + {q}_c], through: [-{q}_h + {q}_c * 0.38268, {z} + {q}_c * 0.92388]), {roof}) }}
'''
    s+=f'  {q}_cup = cut({q}_cup_plan, axis: x, at: {z})\n'
    if grip:
        w=f3(wide)
        s+=f'''  // Hidden groove: the ball's ring floats in it as printed, and rubs on the wall once the joint has turned.
  let {q}_t = gap + bite + 1.42 * gap
  sketch {q}_groove_plan on yz({x}) {{ vee = polygon([[-{q}_h - {q}_t - {w} mm, {z} + {q}_r], [-{q}_h - {w} mm, {z} + {q}_r + {q}_t], [-{q}_h + {w} mm, {z} + {q}_r + {q}_t], [-{q}_h + {q}_t + {w} mm, {z} + {q}_r]]) }}
  {q}_groove = cut({q}_groove_plan, axis: x, at: {z})
''' if wide else f'''  // Hidden groove: the ball's ring floats in it as printed, and rubs on the wall once the joint has turned.
  let {q}_t = gap + bite + 1.42 * gap
  sketch {q}_groove_plan on yz({x}) {{ vee = polygon([[-{q}_h - {q}_t, {z} + {q}_r], [-{q}_h, {z} + {q}_r + {q}_t], [-{q}_h + {q}_t, {z} + {q}_r]]) }}
  {q}_groove = cut({q}_groove_plan, axis: x, at: {z})
'''
    if foot is not None:
        if track: s+=f"""  // Track for the ball's foot, so that the neck can turn.
  sketch {q}_track_plan on yz({x}) {{ track = rect({f3(math.hypot(h,foot)+.32)} mm, {f3(2*foot+.8)} mm, center: [{f3(-h+math.hypot(h,foot)/2+.16)} mm, {z}]) }}
  {q}_track = cut({q}_track_plan, axis: y, at: {f3(-h)} mm)
"""
    return s
def ball2(nm,j,grip=GRIP):
    foot=j['foot']; (cx,h,cz),r=j['c'],j['r']; q=nm; z=f'{f3(cz)} mm'; k=.70711*r
    if foot is None: p=f'path([{f3(-h+r)} mm, {z}], arc([{f3(-h-r)} mm, {z}], through: [{f3(-h)} mm, {f3(cz+r)} mm]))'
    else: p=f'path([0, {z}], line([0, {f3(cz+foot)} mm]), line([{f3(-h+k)} mm, {f3(cz+k)} mm]), arc([{f3(-h-r)} mm, {z}], through: [{f3(-h-.38268*r)} mm, {f3(cz+.92388*r)} mm]))'
    s=f'''
  // Hidden ball{"" if foot is None else " with a flat that sits on the bed"}.
  sketch {q}_plan on yz({f3(cx)} mm) {{ half = {p} }}
  {q} = revolve({q}_plan, axis: x, at: {z})
'''
    if grip: s+=f'''  // Low ring around it that holds a pose by friction.
  let {q}_e = gap + bite
  sketch {q}_ring_plan on yz({f3(cx)} mm) {{ vee = polygon([[{f3(-h)} mm - {q}_e - 0.3 mm, {f3(cz+r-.3)} mm], [{f3(-h)} mm, {f3(cz+r)} mm + {q}_e], [{f3(-h)} mm + {q}_e + 0.3 mm, {f3(cz+r-.3)} mm]]) }}
  {q}_ring = revolve({q}_ring_plan, axis: x, at: {z})
'''
    return s
def lower2(K):   # the tongue is part of the skin file; only its sockets depend on the clearance
    o=f'\n  let tongue_w = {f3(K.wt)} mm\n'+dents(K.cx,K.h,K.z,K.rc,K.hc)
    if GRIP: o+=cheeks(K.cx,K.h,K.z,K.R,K.S,K.rc,False)
    return o
def hingefr(nm,K,flip=False):
    a,b=('[-1, 0, 0]','[1, 0, 0]') if flip else ('[1, 0, 0]','[-1, 0, 0]')
    return fr(nm+'_r',K.cx,K.h,K.z,a,'[0, 0, 1]')+fr(nm+'_l',K.cx,K.h,K.z,b,'[0, 0, 1]')
def limbfr(nm,c): return fr(nm+'_r',*c,'[0, -1, 0]','[1, 0, 0]')+fr(nm+'_l',*c,'[0, 1, 0]','[1, 0, 0]')
hip,sh,nk,wa=C['hip'],C['shoulder'],C['neck'],C['waist']
write('thigh',head('Thigh',6,100)+skin('thigh','Thigh skin, from the leg line to just under the knee.')+cup2('ball',hip,'Hip',grip=False)+KN.upper()+limbfr('hip',hip['c'])+hingefr('knee',KN))
write('shin',head('Shin',6,100)+skin('shin','Shin and calf, with the tongue of the knee.')+lower2(KN)+AN.upper()+hingefr('knee',KN)+hingefr('ankle',AN))
write('foot',head('Foot',6,100)+skin('foot','Foot with a flat sole, and the tongue of the ankle.')+lower2(AN)+hingefr('ankle',AN))
write('upper_arm',head('Upper arm')+skin('upper_arm','Shoulder and upper arm in one smooth piece.')+cup2('ball',sh,'Shoulder')+EL.upper()+limbfr('shoulder',sh['c'])+hingefr('elbow',EL,True))
write('forearm',head('Forearm and hand')+skin('forearm','Forearm, wrist and a relaxed hand, with the tongue of the elbow.')+lower2(EL)+hingefr('elbow',EL,True))
HANDS=os.path.exists(SK+'wrist.json')
if HANDS:
    W=json.load(open(SK+'wrist.json'))
    wr=lambda: fr('wrist_r',W['x'],W['h'],W['z'])+fr('wrist_l',W['x'],W['h'],W['z'],'[0, 0, 1]','[-1, 0, 0]')
    p=OUT+'forearm.part.txt'; t=open(p).read().rstrip()[:-1]; open(p,'w').write(t+wr()+'}\n')
    write('hand',head('Hand',6,100)+skin('hand','Swappable relaxed hand. Push a KASANE pin into it and the forearm.')+wr())
sc,hc,wc,nc=sh['c'],hip['c'],wa['c'],nk['c']
s=head('Torso')+skin('torso','Chest and waist in one piece.')+ballj('shoulder_ball',*sc,sh['r']) if 0 else head('Torso')+skin('torso','Chest and waist in one piece.')+ball2('shoulder_ball',sh)
s+=neckx('shoulder_neck',sc[1],sc[2],[(sh['necks'][0][0],0)]+[tuple(p) for p in sh['necks']]+[(sc[0],0)])
s+=f"  other_shoulder = mirror(shoulder_ball + {'shoulder_ball_ring + ' if GRIP else ''}shoulder_neck, across: yz)\n"
s+=cup2('waist',wa,'Waist')
def funnel():
    r0=wa['neck']/2+.12; d=wc[2]-wa['seam']+3; r1=r0+d*math.tan(math.radians(wa['lean']))
    y=-wc[1]; z0=wc[2]
    return f'''  // Funnel for the waist's neck: the torso can bend and twist on the hidden ball.
  sketch waist_hole_plan on yz(0) {{ half = polygon([[{f3(y)} mm, {f3(z0)} mm], [{f3(y)} mm - {f3(r0)} mm - gap, {f3(z0)} mm], [{f3(y)} mm - {f3(r1)} mm - gap, {f3(z0-d)} mm], [{f3(y)} mm, {f3(z0-d)} mm]]) }}
  waist_hole = cut(waist_hole_plan, axis: y, at: {f3(y)} mm)
'''
s+=funnel()
s+=ball2('head_ball',nk)+necky('head_neck',nc[1],0,[(0,132),(3.6,132),(nk['neck']/2+.9,nc[2]-nk['R']-1.4),(nk['neck']/2,nc[2]-nk['R']+.2),(nk['neck']/2,nc[2]),(0,nc[2])])
s+=fr('print_bed',0,0,115,'[0, 1, 0]','[1, 0, 0]')+fr('waist',*wc)+fr('neck',*nc)+fr('shoulder_r',*sc,'[-1, 0, 0]','[0, 0, 1]')+fr('shoulder_l',-sc[0],*sc[1:],'[-1, 0, 0]','[0, 0, 1]')
write('torso',s)
s=head('Pelvis')+skin('pelvis','Pelvis down to the leg lines, with the hidden end stops of the hips.')
s+=ball2('waist_ball',wa)+necky('waist_neck',wc[1],0,[(0,99.5),(wa['neck']/2+.6,99.5),(wa['neck']/2+.6,wa['seam']-1.2),(wa['neck']/2,wa['seam']-.2),(wa['neck']/2,wc[2]),(0,wc[2])])
s+=ball2('hip_ball',hip,grip=False)+neckx('hip_neck',hc[1],hc[2],[(0,0)]+[tuple(p) for p in hip['necks']]+[(hc[0],0)])
s+=f"  other_hip = mirror(hip_ball + hip_neck, across: yz)\n"
s+=fr('waist_side',*wc,'[0, -1, 0]','[1, 0, 0]')+fr('hip_r',*hc,'[-1, 0, 0]','[0, 0, 1]')+fr('hip_l',-hc[0],*hc[1:],'[-1, 0, 0]','[0, 0, 1]')
write('pelvis',s)
s=head('Head')+skin('head','Quiet, smooth head.')+cup2('neck',nk,'Neck')+f'''  // Mouth, narrower than the ball, with room for the neck to lean.
  sketch neck_mouth_plan on yz(0) {{ half = polygon([[{f3(-nc[1])} mm, {f3(nc[2])} mm], [{f3(-nc[1]-nk['mouth'])} mm, {f3(nc[2]-nk['mouth']*.84)} mm], [{f3(-nc[1]-nk['mouth']-(9-nk['mouth']*.84)*math.tan(math.radians(nk['nod'])))} mm, {f3(nc[2]-9)} mm], [{f3(-nc[1])} mm, {f3(nc[2]-9)} mm]]) }}
  neck_mouth = cut(neck_mouth_plan, axis: y, at: {f3(-nc[1])} mm)
'''+fr('neck_side',*nc,'[0, -1, 0]','[1, 0, 0]')
write('head',s)
open(OUT+'swing_center.part.txt','w').write("""partdown 3
part "Swing center" {
  mass 0 g
  // No body: just the center of a ball, so that swing and spread are two joints.
  frame turn = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
  frame bend = place(origin: [0, 0, 0], z: [-1, 0, 0], x: [0, 0, 1])
  frame side = place(origin: [0, 0, 0], z: [0, -1, 0], x: [1, 0, 0])
  frame axle = place(origin: [0, 0, 0], z: [-1, 0, 0], x: [0, 0, 1])
  frame side_r = place(origin: [0, 0, 0], z: [0, -1, 0], x: [1, 0, 0])
  frame side_l = place(origin: [0, 0, 0], z: [0, 1, 0], x: [-1, 0, 0])
}
""")
L=C.get('limits',{}); lim=lambda k,a,b: f"{L.get(k,[a,b])[0]:g}..{L.get(k,[a,b])[1]:g} deg"
G='gap: gap, gap_z: gap_z, bite: bite'
A=f'''partdown 3
assembly "Print-in-place mannequin" {{
  param gap = 0.3 mm in 0.15..0.45 mm "Joint clearance, sideways"
  param gap_z = 0.32 mm in 0.2..0.5 mm "Joint clearance, under roofs"
  param bite = 0.05 mm in 0..0.3 mm "How far the grip rings press"
  param arm_out = {C.get("arm_out",14)} deg in 8..18 deg "Arms out when printed"

  use torso = part("torso.part", {G})
  use pelvis = part("pelvis.part", {G})
  use head = part("head.part", {G})
'''
for sd,mi in(('r',''),('l',', mirror: yz')):
    A+=f'  use shoulder_{sd} = part("swing_center.part")\n  use hip_{sd} = part("swing_center.part")\n'
    if HANDS: A+=f'  use hand_{sd} = part("hand.part"{mi})\n'
    for p in('upper_arm','forearm','thigh','shin','foot'): A+=f'  use {p}_{sd} = part("{p}.part", {G}{mi})\n'
A+=f'''
  use waist_a = part("swing_center.part")
  use waist_b = part("swing_center.part")
  use neck_a = part("swing_center.part")
  use neck_b = part("swing_center.part")

  // Waist and neck are hidden balls; three joints in one place state their uneven ranges. The waist turns; its level seam keeps it upright.
  joint waist_turn = revolute(torso.waist, waist_a.turn, same_way: true, limit: {lim('waist_turn',-60,60)})
  joint waist_bend = revolute(waist_a.bend, waist_b.bend, same_way: true, limit: {lim('waist_bend',-1.8,1.8)})
  joint waist_side = revolute(waist_b.side, pelvis.waist_side, same_way: true, limit: {lim('waist_side',-1.3,1.3)})
  joint neck_turn = revolute(torso.neck, neck_a.turn, same_way: true, limit: {lim('neck_turn',-75,75)})
  joint neck_nod = revolute(neck_a.bend, neck_b.bend, same_way: true, limit: {lim('neck_nod',-10,18)})
  joint neck_side = revolute(neck_b.side, head.neck_side, same_way: true, limit: {lim('neck_side',-12,12)})
'''
for sd,q in(('r',1),('l',-1)):
    side='right' if q>0 else 'left'
    A+=f'''
  joint {side}_shoulder_swing = revolute(torso.shoulder_{sd}, shoulder_{sd}.axle, same_way: true, limit: {lim('shoulder_swing',-60,160)})
  joint {side}_shoulder_out = revolute(shoulder_{sd}.side_{sd}, upper_arm_{sd}.shoulder_{sd}, same_way: true, limit: {lim('shoulder_out',2,50)}, at: arm_out)
  joint {side}_elbow = revolute(upper_arm_{sd}.elbow_{sd}, forearm_{sd}.elbow_{sd}, same_way: true, limit: {lim('elbow',-3,100)})
  {f"joint {side}_wrist = fixed(forearm_{sd}.wrist_{sd}, hand_{sd}.wrist_{sd}, same_way: true)" if HANDS else ""}
  joint {side}_hip_swing = revolute(pelvis.hip_{sd}, hip_{sd}.axle, same_way: true, limit: {lim('hip_swing',-6,82)})
  joint {side}_hip_out = revolute(hip_{sd}.side_{sd}, thigh_{sd}.hip_{sd}, same_way: true, limit: {lim('hip_out',0,30)})
  joint {side}_knee = revolute(thigh_{sd}.knee_{sd}, shin_{sd}.knee_{sd}, same_way: true, limit: {lim('knee',-3,95)})
  joint {side}_ankle = revolute(shin_{sd}.ankle_{sd}, foot_{sd}.ankle_{sd}, same_way: true, limit: {lim('ankle',-2.6,50)})
'''
A+='}\n'
open(OUT+'main.asm.txt','w').write(A)

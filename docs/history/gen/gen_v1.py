P='/home/claude/cad-9f56/project/'
ARM='#d8dadc'; ACC='#e8622c'
def head(title,color,extra=''):
    return f'''partdown 3
part "{title}" {{
  material "PLA"
  color "{color}"
  made by print(walls: 4, infill: 40, layer: 0.12 mm, in_place: true, supports: false)

  param gap = 0.3 mm in 0.2..0.45 mm "Joint clearance"
{extra}'''
def socket(n,cx,cz,r,mouth,al=50,why='',L=9):
    s=f'''
  // Cup for a ball: open to the bed at the back, with a pointed roof that prints without support.
  param {n}_r = {r} mm in {r-.4:.1f}..{r+.4:.1f} mm "{why} ball radius"
  let {n}_h = 0.85 * {r} mm
  let {n}_c = {n}_r + gap
  let {n}_b = sqrt({n}_c * {n}_c - {n}_h * {n}_h)
  let {n}_k = {n}_c * 0.70711
  sketch {n}_cup_plan on yz({cx} mm) {{ half = path([1 mm, {cz} mm], line([1 mm, {cz} mm + {n}_b]), line([0, {cz} mm + {n}_b]), arc([-{n}_h - {n}_k, {cz} mm + {n}_k], through: [-{n}_h, {cz} mm + {n}_c]), line([-{n}_h - {n}_c * 1.41421 + 0.7 mm, {cz+.7} mm]), line([-{n}_h - {n}_c * 1.41421 + 0.7 mm, {cz} mm])) }}
  {n}_cup = cut({n}_cup_plan, axis: x, at: {cz} mm)
  // The mouth holds the ball in, and leaves room for the neck to lean.
'''
    if mouth in'ud':
        sg=1 if mouth=='u' else -1
        pts=f'[[-{n}_h, {cz} mm], [-{n}_h - {L} mm * tan({al} deg), {cz+sg*L} mm], [-{n}_h, {cz+sg*L} mm]]'
        s+=f'''  sketch {n}_mouth_plan on yz({cx} mm) {{ half = polygon({pts}) }}
  {n}_mouth = cut({n}_mouth_plan, axis: y, at: -{n}_h)
'''
    else: # -x
        pts=f'[[{cx} mm, {cz} mm], [{cx-L} mm, {cz} mm + {L} mm * tan({al} deg)], [{cx-L} mm, {cz} mm]]'
        s+=f'''  sketch {n}_mouth_plan on xz({n}_h) {{ half = polygon({pts}) }}
  {n}_mouth = cut({n}_mouth_plan, axis: x, at: {cz} mm)
'''
    return s
def slot(n,cx,cz,neck,top,L=9):
    # top = x reach at +L
    return f'''  // Slot, narrower than the ball, that lets the limb swing out sideways.
  sketch {n}_slot_plan on xz({n}_h) {{ fan = offset(polygon([[{cx} mm, {cz} mm], [{cx-L} mm, {cz} mm], [{cx-L} mm, {cz+L} mm], [{cx+top} mm, {cz+L} mm]]), {neck/2+.35:.2f} mm) }}
  {n}_slot = cut({n}_slot_plan, depth: {neck+.7:.1f} mm, both: true)
'''
def ball(n,cx,cz,r):
    return f'''
  // Ball with a flat that sits on the bed.
  sketch {n}_plan on yz({cx} mm) {{ half = path([{-.85*r+r:.3f} mm, {cz} mm], arc([{-.85*r-r:.3f} mm, {cz} mm], through: [{-.85*r:.3f} mm, {cz+r} mm])) }}
  {n} = revolve({n}_plan, axis: x, at: {cz} mm)
'''
def rodz(n,cx,y,z0,z1,d):
    return f'''  sketch {n}_plan on xy({z0} mm) {{ rod = circle(d: {d} mm, center: [{cx} mm, {y:.3f} mm]) }}
  {n} = extrude({n}_plan, {z1-z0:.2f} mm)
'''
BED='''
  // Everything stands on one bed plane, the figure's back.
  back_flat = cut(below: xz)
'''
def wedge(cx,h,cz,W,sg,v):
    # v=+1 upper limb, -1 lower limb
    return f'''  // Bevel that lets the limb fold.
  sketch fold_plan on yz({cx} mm) {{ wedge = polygon([[{-h} mm, {cz+v*.4:.2f} mm], [{-h+sg*14:.2f} mm, {cz+v*(.4+1.33*14):.2f} mm], [{-h+sg*14:.2f} mm, {cz+v*.4:.2f} mm]]) }}
  fold = cut(fold_plan, depth: 16 mm, both: true)
'''
def fork(cx,h,cz,R,W,w,rc,hc,up=6.5,sg=-1,ew=1.15):
    t=f'({W} mm - 2 * {w} mm - 2 * gap)'
    return f'''
  // Fork of the hinge, seen as two round side discs.
  sketch fork_plan on yz({cx} mm) {{ cheek = slot(from: [{-h} mm, {cz} mm], to: [{-h} mm, {cz+up} mm], width: {2*R} mm, end_width: {ew*R:.2f} mm) }}
  fork_arm = extrude(fork_plan, {W} mm, both: true)
'''+wedge(cx,h,cz,W,sg,1)+f'''  sketch disc_plan on yz({cx} mm) {{ disc = circle(r: {R} mm, center: [{-h} mm, {cz} mm]) }}
  fork = extrude(disc_plan, {W} mm, both: true)
  sketch fork_gap_plan on yz({cx} mm) {{ way = slot(from: [{-h} mm, {cz} mm], to: [{-h} mm, {cz-9} mm], width: {2*R} mm + 2 * gap) }}
  fork_gap = cut(fork_gap_plan, depth: {W-2*w:.2f} mm, both: true)
  // Cones on the inside of the discs are the hinge pin.
  let pin_x = {W/2-w:.3f} mm
  sketch pin_plan on xz({h} mm) {{
    right = polygon([[{cx} mm + pin_x + 0.4 mm, {cz} mm], [{cx} mm + pin_x + 0.4 mm, {cz+rc} mm], [{cx} mm + pin_x, {cz+rc} mm], [{cx} mm + pin_x - {hc} mm, {cz+rc-hc:.2f} mm], [{cx} mm + pin_x - {hc} mm, {cz} mm]])
    left = polygon([[{cx} mm - pin_x - 0.4 mm, {cz} mm], [{cx} mm - pin_x - 0.4 mm, {cz+rc} mm], [{cx} mm - pin_x, {cz+rc} mm], [{cx} mm - pin_x + {hc} mm, {cz+rc-hc:.2f} mm], [{cx} mm - pin_x + {hc} mm, {cz} mm]])
  }}
  pins = revolve(pin_plan, axis: x, at: {cz} mm)
  // Round dimple on the outside of each disc, for looks.
  sketch cap_plan on yz({cx+W/2} mm) {{ ring_mark = circle(r: {R-.9:.2f} mm, center: [{-h} mm, {cz} mm]) - circle(r: {R-1.5:.2f} mm, center: [{-h} mm, {cz} mm]) }}
  cap_mark = cut(cap_plan, depth: 0.4 mm)
'''
def tongue(cx,h,cz,R,W,w,rc,hc,down=6.5,ny=None,room=True,sg=-1):
    ny=ny or R-1
    return (wedge(cx,h,cz,W,sg,-1) if sg<0 else '')+(f'''
  // Room for the round discs of the fork.
  sketch disc_room_plan on yz({cx} mm) {{ room = circle(r: {R} mm + gap, center: [{-h} mm, {cz} mm]) }}
  disc_room = cut(disc_room_plan, depth: 14 mm, both: true)
''' if room else '')+f'''
  // Tongue that turns between them.
  let tongue_w = {W-2*w:.2f} mm - 2 * gap
  sketch tongue_plan on yz({cx} mm) {{
    eye = circle(r: {R} mm, center: [{-h} mm, {cz} mm])
    stem = rect({2*ny} mm, {down} mm, center: [{-h} mm, {cz-down/2} mm])
    outline = eye + stem
  }}
  tongue = extrude(tongue_plan, tongue_w, both: true)
  // Cone sockets for the hinge pins, one clearance larger all round.
  let dent_r = {rc} mm + 0.414 * gap
  sketch dent_plan on xz({h} mm) {{
    right = polygon([[{cx} mm + tongue_w / 2 + 0.3 mm, {cz} mm], [{cx} mm + tongue_w / 2 + 0.3 mm, {cz} mm + dent_r + 0.3 mm], [{cx} mm + tongue_w / 2 - {hc} mm, {cz} mm + dent_r - {hc} mm], [{cx} mm + tongue_w / 2 - {hc} mm, {cz} mm]])
    left = polygon([[{cx} mm - tongue_w / 2 - 0.3 mm, {cz} mm], [{cx} mm - tongue_w / 2 - 0.3 mm, {cz} mm + dent_r + 0.3 mm], [{cx} mm - tongue_w / 2 + {hc} mm, {cz} mm + dent_r - {hc} mm], [{cx} mm - tongue_w / 2 + {hc} mm, {cz} mm]])
  }}
  dents = cut(dent_plan, axis: x, at: {cz} mm)
  // Relief at the bed, where the first layer spreads.
  sketch relief_plan on xz(0.4 mm) {{
    right = rect(1 mm, {R+down} mm, center: [{cx} mm + tongue_w / 2 + 0.25 mm, {cz+(R-down)/2} mm])
    left = rect(1 mm, {R+down} mm, center: [{cx} mm - tongue_w / 2 - 0.25 mm, {cz+(R-down)/2} mm])
  }}
  relief = cut(relief_plan, depth: 0.6 mm)
'''
def fr(n,x,y,z,zz='[0, 0, 1]',xx='[1, 0, 0]'):
    return f'  frame {n} = place(origin: [{x} mm, {y:.3f} mm, {z} mm], z: {zz}, x: {xx})\n'
def V(l): return '['+', '.join(f'{v} mm' for v in l)+']'
def limb(pts,ds,blend=None,pair=False,extra=''):
    d='['+', '.join(V(x) if isinstance(x,(list,tuple)) else f'{x} mm' for x in ds)+']'
    return f'limb([{", ".join(V(p) for p in pts)}], d: {d}'+(f', blend: {blend} mm' if blend is not None else '')+(', pair: true' if pair else '')+extra+')'
def bl(at,d,blend=None,pair=False):
    return f'ball({V(at)}, d: {V(d)}'+(f', blend: {blend} mm' if blend is not None else '')+(', pair: true' if pair else '')+')'
def rs(shape,by,blend=.35): return f'raise({shape}, by: {by} mm, blend: {blend} mm)'
def groove(lines,d=.7,on=True):
    return 'cut(['+', '.join(limb(l,[d]*len(l)) for l in lines)+'], on_surface: 0, blend: 0.15 mm)'
def sculpt(n,items,blend=2.5,detail=.25):
    return f'  {n} = sculpt([\n    '+',\n    '.join(items)+f'\n  ], blend: {blend} mm, detail: {detail} mm)\n'
def slab(poly,t,at,on='xz',corner=.8,pair=False,turn=None):
    return f'slab(polygon([{", ".join(V(p) for p in poly)}], corner: {corner} mm), {t} mm, on: {on}, at: {V(at)}'+(f', turn: [{turn[0]} deg, {turn[1]} deg, {turn[2]} deg]' if turn else '')+(', pair: true' if pair else '')+')'
def write(n,s): open(P+n+'.part.txt','w').write(s+'}\n')

# ---- geometry
S=(13,97,3.1); H=(8,61,3.5); W1=(0,68.3,3.5); W2=(0,82,3.5); N1=(0,101.5,3.0); N2=(0,109,3.0)
WR=(13,57.5,2.4); AN=(8,4.7,3.1)
EL=dict(cx=13,h=3.2,cz=75,R=3.7,W=7.6,w=1.7,rc=2.2,hc=1.3); KN=dict(cx=8,h=3.6,cz=33.5,R=4.1,W=8.6,w=1.9,rc=2.4,hc=1.4)
hh=lambda r:.85*r

# upper arm
s=head('Upper arm',ARM)+'\n  // Shoulder armor over a slim arm.\n'+sculpt('body',[
 limb([(13.2,-3.3,97),(13.2,-3.6,95)],[(9.8,10,9.8),(9.4,9.8,9)]),
 limb([(13.1,-3.7,92),(13,-3.8,87),(13,-3.3,80.6)],[(7.6,8.6,6),(7.4,8.6,6),(7.4,7.4,4)],2),
 rs(slab([(-7,2.2),(7,2.2),(7,12),(-7,12)],30,(13.2,0,89.8)),.55),
 groove([[(17.5,-1,89.5),(16.5,-6,88.2),(13,-9,87.4),(9.5,-6,88.2),(9,-1,89.5)],[(13,-10,96.5),(13,-10,99.5),(13,-8,103)]]),
 rs(slab([(-1.9,-4.5),(1.9,-4.5),(2.4,2.6),(-2.4,2.6)],8,(13,-9,84.3)),.45),
])
s+=fork(**EL)+socket('ball',13,97,3.1,'x',56,'Shoulder')+slot('ball',13,97,3.2,-5)+BED
s+=fr('shoulder_r',13,-hh(3.1),97,'[0, -1, 0]','[1, 0, 0]')+fr('shoulder_l',13,-hh(3.1),97,'[0, 1, 0]','[1, 0, 0]')+fr('elbow_r',13,-3.2,75,'[-1, 0, 0]','[0, 0, 1]')+fr('elbow_l',13,-3.2,75,'[1, 0, 0]','[0, 0, 1]')
write('upper_arm',s)

# forearm
s=head('Forearm',ARM)+'\n  // Forearm armor, widest below the elbow.\n'+sculpt('body',[
 limb([(13,-3.6,69.2),(13.1,-3.9,66),(13,-3.2,58.3)],[(7.4,7.4,3),(8,8.6,5),(7.9,7.4,6)]),
 rs(slab([(-2.3,-5.2),(2.3,-5.2),(2.6,4.2),(-2.6,4.2)],8,(13,-9,65)),.5),
 groove([[(17.5,-.8,61),(17,-5,61),(13,-8,61),(9,-5,61),(8.5,-.8,61)],[(18,-3.4,68.5),(18,-3.4,65),(18,-2.6,61.4)]]),
])
s+=tongue(**EL,down=6,room=False)+socket('wrist',13,57.5,2.4,'d',50,'Wrist',7)+BED
s+=fr('elbow_r',13,-3.2,75,'[-1, 0, 0]','[0, 0, 1]')+fr('elbow_l',13,-3.2,75,'[1, 0, 0]','[0, 0, 1]')+fr('wrist',13,-hh(2.4),57.5)
write('forearm',s)

# hand
fing=[limb([(12.9,y,50.5),(13,y,47.6),(12.3,y,l)],[(2.5,1.75,2.5),(2.2,1.7,2),(1.9,1.6,1.7)],.2) for y,l in((-.95,45.6),(-2.4,44.9),(-3.85,44.7),(-5.3,45.2))]
s=head('Hand',ARM)+'\n  // Relaxed hand, palm toward the thigh.\n'+sculpt('body',[
 limb([(13.1,-3.1,52.6),(13.1,-3.1,50.4)],[(3.6,6.6,3.4),(3.4,7,3.2)],.8)]+fing+[
 limb([(12.6,-5.6,52),(12,-7.3,50),(11.7,-7.6,47.9)],[(2.6,2.4,2.6),(2.2,2.2,2.2),(1.8,1.8,1.8)],.7),
 rs(slab([(-3,-1.6),(-.4,-1.6),(-.4,1.6),(-3,1.6)],6,(15,0,51.7),on='yz').replace('-3 mm','-5.2 mm').replace('-0.4 mm','-0.9 mm'),.35),
],1.2,.18)
s+=ball('ball',13,57.5,2.4)+rodz('neck',13,-hh(2.4),52.5,57.5,2.7)+BED+fr('wrist',13,-hh(2.4),57.5)
write('hand',s)

# chest
s=head('Chest',ARM)+'\n  // Rib cage, collar and chest plates.\n'+sculpt('body',[
 limb([(0,-4.4,82.2),(0,-4.9,89),(0,-5,95),(0,-4.2,99)],[(12.5,9.6,6),(17.5,12.2,8),(19,12.4,8),(14,9.6,6)]),
 bl((0,-3.2,100.5),(9.8,8.6,7),2),
 rs(slab([(.45,-4.6),(6.4,-3.6),(8.6,1),(8,4),(.45,3.4)],9,(0,-10,94),pair=True),.9),
 rs(slab([(-1.6,-3),(1.6,-3),(2.6,3),(-2.6,3)],8,(0,-10,86.2)),.6),
 groove([[(3.6,-11,88.8),(6.5,-9,87),(9.5,-5,85.5),(9,-1,84.8)],[(-3.6,-11,88.8),(-6.5,-9,87),(-9.5,-5,85.5),(-9,-1,84.8)]]),
 'cut(ball([0, -13 mm, 93.6 mm], d: [3.6 mm, 5 mm, 3.6 mm]), blend: 0.1 mm)',
 f'cut(ball([13.2 mm, -3.2 mm, 96.6 mm], d: [11.2 mm, 40 mm, 11.6 mm]), blend: 0.2 mm)',
 f'cut(ball([-13.2 mm, -3.2 mm, 96.6 mm], d: [11.2 mm, 40 mm, 11.6 mm]), blend: 0.2 mm)',
])
s+=ball('shoulder_ball',13,97,3.1)+f'''  sketch shoulder_neck_plan on yz(5 mm) {{ rod = circle(d: 3.2 mm, center: [{-hh(3.1):.3f} mm, 97 mm]) }}
  shoulder_neck = extrude(shoulder_neck_plan, 8 mm)
  other_shoulder = mirror(shoulder_ball + shoulder_neck, across: yz)
'''
s+=socket('waist',0,82,3.5,'d',50,'Waist')+socket('neck',0,101.5,3.0,'u',50,'Neck')+BED
s+=fr('waist',0,-hh(3.5),82)+fr('neck_base',0,-hh(3),101.5)+fr('shoulder_r',13,-hh(3.1),97,'[-1, 0, 0]','[0, 0, 1]')+fr('shoulder_l',-13,-hh(3.1),97,'[-1, 0, 0]','[0, 0, 1]')
write('chest',s)

# abdomen
s=head('Abdomen',ACC)+'\n  // Slim waist with stacked plates.\n'+sculpt('body',[
 limb([(0,-3.7,73.4),(0,-3.8,77)],[(12,8.4,3.4),(11.6,8.6,3.4)]),
 groove([[(-7,-.8,75.2),(-5.5,-5,75.2),(0,-9,75.2),(5.5,-5,75.2),(7,-.8,75.2)],[(0,-9,78.4),(0,-9,75.2),(0,-9,72)]]),
],2)
s+=ball('low_ball',0,68.3,3.5)+ball('high_ball',0,82,3.5)+rodz('spine',0,-hh(3.5),68.3,82,3.8)+BED
s+=fr('pelvis',0,-hh(3.5),68.3)+fr('chest',0,-hh(3.5),82)
write('abdomen',s)

# pelvis
s=head('Pelvis',ARM)+'\n  // Hip block, narrow between the thighs.\n'+sculpt('body',[
 bl((0,-3.7,67.6),(12.6,9,8.8)),
 limb([(0,-4,65),(0,-4,59.5)],[(6.4,9.4,5),(5.4,8.4,4.4)],1.5),
 rs(slab([(-2,-7),(2,-7),(3,3.5),(-3,3.5)],8,(0,-9,65)),.5),
 'cut(slab(rect(6 mm, 24 mm), 40 mm, on: xz, at: [8.1 mm, 0, 64 mm], pair: true), blend: 0.2 mm)',
 'cut(ball([8.2 mm, -3 mm, 61 mm], d: [11.4 mm, 40 mm, 11.4 mm]), blend: 0.2 mm)','cut(ball([-8.2 mm, -3 mm, 61 mm], d: [11.4 mm, 40 mm, 11.4 mm]), blend: 0.2 mm)',
])
s+=ball('hip_ball',8,61,3.5)+f'''  sketch hip_neck_plan on yz(0 mm) {{ rod = circle(d: 3.6 mm, center: [{-hh(3.5):.3f} mm, 61 mm]) }}
  hip_neck = extrude(hip_neck_plan, 8 mm)
  other_hip = mirror(hip_ball + hip_neck, across: yz)
'''
s+=socket('waist',0,68.3,3.5,'u',50,'Waist')+BED+'  high_flat = cut(above: xy(70.9 mm))\n'
s+=fr('waist',0,-hh(3.5),68.3)+fr('hip_r',8,-hh(3.5),61,'[-1, 0, 0]','[0, 0, 1]')+fr('hip_l',-8,-hh(3.5),61,'[-1, 0, 0]','[0, 0, 1]')
write('pelvis',s)

# thigh
s=head('Thigh',ARM)+'\n  // Thigh armor over the hip cup.\n'+sculpt('body',[
 limb([(8.3,-3.8,61),(8.7,-4.1,58)],[(10.6,10.8,10.4),(9.6,10.2,8)]),
 limb([(8.6,-4.4,54),(8.3,-4.5,47),(8,-3.8,39.6)],[(9.6,10.6,8),(9.4,10.8,7),(8.6,8.6,4)],2),
 rs(slab([(-2.6,-8.5),(2.6,-8.5),(3.6,5),(-3.6,5)],9,(8,-10.5,50.5)),.6),
 'cut(slab(rect(6 mm, 16 mm), 6 mm, on: xz, round: 0.4 mm, turn: [0, 0, -35 deg], at: [2.7 mm, -9.6 mm, 57 mm]), blend: 0.6 mm)',
 groove([[(14,-1,57.5),(12.8,-6,56.6),(8,-11,55.8),(3.6,-6,56.6),(3,-1,57.5)],[(14,-4.5,55.5),(14,-4.6,50),(13,-3.8,42)]]),
])
s+=fork(**KN,up=6,sg=1,ew=1.6)+socket('ball',8,61,3.5,'x',53,'Hip')+slot('ball',8,61,3.6,-9)+BED
s+=fr('hip_r',8,-hh(3.5),61,'[0, -1, 0]','[1, 0, 0]')+fr('hip_l',8,-hh(3.5),61,'[0, 1, 0]','[1, 0, 0]')+fr('knee_r',8,-3.6,33.5,'[1, 0, 0]','[0, 0, 1]')+fr('knee_l',8,-3.6,33.5,'[-1, 0, 0]','[0, 0, 1]')
write('thigh',s)

# shin
s=head('Shin',ARM)+'\n  // Shin guard and calf.\n'+sculpt('body',[
 limb([(8,-4,27.6),(8.1,-4.4,23),(8,-3.9,16),(8,-3,11.4)],[(8,8.2,3),(8.8,10.2,6),(7.4,8.6,6),(6,6.4,3.6)]),
 rs(slab([(-2,-8.5),(2,-8.5),(3,5.5),(0,7.5),(-3,5.5)],9,(8,-10,21)),.7),
 groove([[(13,-1,17),(12,-5,16.2),(8,-9,15.4),(4,-5,16.2),(3,-1,17)],[(13.5,-4,27),(13.5,-4,22),(12.5,-3.4,17.4)]]),
])
s+=tongue(**KN,down=7.5,sg=1)+ball('ankle_ball',8,4.7,3.1)+rodz('ankle_neck',8,-hh(3.1),4.7,12,3.5)+BED
s+=fr('knee_r',8,-3.6,33.5,'[1, 0, 0]','[0, 0, 1]')+fr('knee_l',8,-3.6,33.5,'[-1, 0, 0]','[0, 0, 1]')+fr('ankle',8,-hh(3.1),4.7)
write('shin',s)

# foot
s=head('Foot',ARM)+'\n  // Boot with the ankle cup in the heel.\n'+sculpt('body',[
 limb([(8,-3.2,3.6),(8,-6.5,3.2)],[(9.6,9,9.6),(9.2,8,7.6)]),
 limb([(8,-7,2.4),(8.1,-14.6,1.6)],[(8.8,6,6.6),(9,6.4,4.6)],2),
 groove([[(13,-11.6,.6),(12,-11.6,3),(8,-11.6,6),(4,-11.6,3),(3,-11.6,.6)],[(14,-1,1.5),(14,-8,1.5),(13.4,-16,1.4)],[(2,-1,1.5),(2,-8,1.5),(2.6,-16,1.4)]]),
])
s+=socket('ankle',8,4.7,3.1,'u',50,'Ankle',7)+BED+'  // Flat sole to stand on.\n  sole = cut(below: xy)\n  collar_flat = cut(above: xy(7.4 mm))\n'+fr('ankle',8,-hh(3.1),4.7)
write('foot',s)

# neck
s=head('Neck',ACC)+ball('low_ball',0,101.5,3)+ball('high_ball',0,109,3)+rodz('stem',0,-hh(3),101.5,109,3.2)+f'''  // Collar ring.
  sketch collar_plan on xy(104.6 mm) {{ disc = circle(d: 5.4 mm, center: [0, {-hh(3):.3f} mm]) }}
  collar = extrude(collar_plan, 1.1 mm)
'''+BED+fr('chest',0,-hh(3),101.5)+fr('skull',0,-hh(3),109)
write('neck',s)

# head
s=head('Head',ARM)+'\n  // Helmet with a smooth face visor.\n'+sculpt('body',[
 bl((0,-5.2,113.6),(11.4,14.4,12.8)),
 limb([(0,-7.4,109.4),(0,-9.6,107.6)],[(8.6,8,6),(5.4,5,4)],2.2),
 bl((0,-2.7,109.6),(9.6,8.4,8),1.5),
 'raise('+slab([(-6.5,109.4),(-2.2,108.6),(2.2,108.6),(6.5,109.4),(6.5,115.2),(-6.5,115.2)],10,(0,-12.8,0))+', by: -0.5 mm, blend: 0.3 mm)',
 rs(slab([(-.9,115.6),(.9,115.6),(1.3,124),(-1.3,124)],20,(0,-8,0)),.55),
 groove([[(7,-2.6,107.5),(7,-3,112),(6,-3.2,117),(0,-3.4,121),(-6,-3.2,117),(-7,-3,112),(-7,-2.6,107.5)]]),
 limb([(5.1,-5.2,112.4),(5.9,-5.2,112.4)],[(.8,4,4),(.8,3.4,3.4)],.1,True),
],2.5,.22)
s+=socket('skull',0,109,3.0,'d',50,'Head',7)+BED+'  jaw_flat = cut(below: xy(105.9 mm))\n'+fr('skull',0,-hh(3),109)
write('head',s)

open(P+'swing_center.part.txt','w').write("""partdown 3
part "Swing center" {
  mass 0 g
  // No body: just the center of a ball, so that swing and spread are two joints.
  frame axle = place(origin: [0, 0, 0], z: [-1, 0, 0], x: [0, 0, 1])
  frame side_r = place(origin: [0, 0, 0], z: [0, -1, 0], x: [1, 0, 0])
  frame side_l = place(origin: [0, 0, 0], z: [0, 1, 0], x: [-1, 0, 0])
}
""")
A='''partdown 3
assembly "Print-in-place android" {
  param gap = 0.3 mm in 0.2..0.45 mm "Joint clearance"
  param arm_out = 10 deg in 8..14 deg "Arms out when printed"

  use pelvis = part("pelvis.part", gap: gap)
  use abdomen = part("abdomen.part", gap: gap)
  use chest = part("chest.part", gap: gap)
  use neck = part("neck.part", gap: gap)
  use head = part("head.part", gap: gap)
'''
for sd,mi in(('r',''),('l',', mirror: yz')):
    A+=f'  use shoulder_{sd} = part("swing_center.part")\n  use hip_{sd} = part("swing_center.part")\n'
    for p in('upper_arm','forearm','hand','thigh','shin','foot'):
        A+=f'  use {p}_{sd} = part("{p}.part", gap: gap{mi})\n'
A+='''
  joint waist = ball(pelvis.waist, abdomen.pelvis, same_way: true, limit: 14 deg)
  joint spine = ball(abdomen.chest, chest.waist, same_way: true, limit: 14 deg)
  joint neck_base = ball(chest.neck_base, neck.chest, same_way: true, limit: 14 deg)
  joint head_tilt = ball(neck.skull, head.skull, same_way: true, limit: 12 deg)
'''
for sd,q in(('r',1),('l',-1)):
    side='right' if q>0 else 'left'
    A+=f'''
  joint {side}_shoulder_swing = revolute(chest.shoulder_{sd}, shoulder_{sd}.axle, same_way: true, limit: -170..170 deg)
  joint {side}_shoulder_out = revolute(shoulder_{sd}.side_{sd}, upper_arm_{sd}.shoulder_{sd}, same_way: true, limit: 8..60 deg, at: arm_out)
  joint {side}_elbow = revolute(upper_arm_{sd}.elbow_{sd}, forearm_{sd}.elbow_{sd}, same_way: true, limit: 0..105 deg)
  joint {side}_wrist = ball(forearm_{sd}.wrist, hand_{sd}.wrist, same_way: true, limit: 14 deg)
  joint {side}_hip_swing = revolute(pelvis.hip_{sd}, hip_{sd}.axle, same_way: true, limit: -110..110 deg)
  joint {side}_hip_out = revolute(hip_{sd}.side_{sd}, thigh_{sd}.hip_{sd}, same_way: true, limit: -3..45 deg)
  joint {side}_knee = revolute(thigh_{sd}.knee_{sd}, shin_{sd}.knee_{sd}, same_way: true, limit: 0..100 deg)
  joint {side}_ankle = ball(shin_{sd}.ankle, foot_{sd}.ankle, same_way: true, limit: 14 deg)
'''
A+='}\n'
open(P+'main.asm.txt','w').write(A)
import json
json.dump({"v":1,"createdOnFiles":{"v":1,"at":"2026-12-28T08:18:00Z"},"title":"人体比率 print-in-place ロボ","units":"metric","couldInjure":True,"risks":[],"suggest":[{"title":"Try it","about":"床に立たせてポーズをつける"},{"title":"Simulate pull","about":"関節はどの力で外れるか"},{"title":"Compare sizes","about":"120mmと150mmの強さを比べる"}]},open(P+'design.json','w'),ensure_ascii=False,indent=1)
json.dump({"name":"Bambu Lab A1 mini","bed":["180 mm"]*3},open(P+'printer.txt','w'))

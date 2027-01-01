import math,os
GRIP=os.environ.get('GRIP','1')=='1'
COL='#e8e2d6'
D={}   # design numbers, filled by gen
def n(v): return f'{v:.4g}' if abs(v)<1000 else f'{v:.1f}'
def f3(v): return f'{v:.3f}'.rstrip('0').rstrip('.')
def head(title,walls=4,infill=60):
    return f'''partdown 3
part "{title}" {{
  material "PLA"
  color "{COL}"
  made by print(walls: {walls}, infill: {infill}, layer: 0.16 mm, in_place: true, supports: false)

  param gap = 0.3 mm in 0.15..0.45 mm "Joint clearance, sideways"
  param gap_z = 0.32 mm in 0.2..0.5 mm "Joint clearance, under roofs"
  param bite = 0.05 mm in 0..0.3 mm "How far the grip rings press"

'''
def V(l): return '['+', '.join(f3(v)+' mm' for v in l)+']'
def P(p): return V((p[0],-p[1],p[2]))
def _d(ds): return '['+', '.join(V(x) if isinstance(x,(list,tuple)) else f3(x)+' mm' for x in ds)+']'
def _o(blend,pair): return (f', blend: {f3(blend)} mm' if blend is not None else '')+(', pair: true' if pair else '')
def limb(pts,ds,blend=None,pair=False): return f'limb([{", ".join(P(p) for p in pts)}], d: {_d(ds)}{_o(blend,pair)})'
def ball_(at,d,blend=None,pair=False): return f'ball({P(at)}, d: {V(d)}{_o(blend,pair)})'
def cut_(s,blend=.2): return f'cut({s}, blend: {f3(blend)} mm)'
def disc(cx,h,cz,r,W,rnd,g=False,blend=None):
    a=' + gap' if g else ''; b=' + 2 * gap' if g else ''
    return f'slab(circle(r: {f3(r)} mm{a}, center: [{f3(-h)} mm, {f3(cz)} mm]), {f3(W)} mm{b}, on: yz, round: {f3(rnd)} mm, at: [{f3(cx)} mm, 0, 0]{_o(blend,False)})'
def yzslab(poly,W,cx=0,rnd=1,blend=None,corner=0):   # poly in (h,z)
    c=f', corner: {f3(corner)} mm' if corner else ''
    return f'slab(polygon([{", ".join(V((-h,z)) for h,z in poly)}]{c}), {f3(W)} mm, on: yz, round: {f3(rnd)} mm, at: [{f3(cx)} mm, 0, 0]{_o(blend,False)})'
def sculpt(items,blend=2.5,detail=.25,name='body',why='One smooth skin.'):
    return f'  // {why}\n  {name} = sculpt([\n    '+',\n    '.join(items)+f'\n  ], blend: {f3(blend)} mm, detail: {f3(detail)} mm)\n'
BED='''
  // Everything stands on one bed plane, the figure's back.
  back_flat = cut(below: xz)
'''
def fr(nm,x,h,z,zz='[0, 0, 1]',xx='[1, 0, 0]'): return f'  frame {nm} = place(origin: {P((x,h,z))}, z: {zz}, x: {xx})\n'
# polar point on yz around (h,cz); angle from front (+h) toward up; r is an expression
def pp(h,cz,a,r): 
    c,s=math.cos(math.radians(a)),math.sin(math.radians(a))
    return f'[{f3(-h)} mm - {c:.5f} * {r}, {f3(cz)} mm + {s:.5f} * {r}]'
def fan(h,cz,a0,a1,r0,r1):
    k=max(2,int(abs(a1-a0)/10)); A=[a0+(a1-a0)*i/k for i in range(k+1)]
    inner=[f'[{f3(-h)} mm, {f3(cz)} mm]'] if r0 is None else [pp(h,cz,a,r0) for a in A[::-1]]
    return 'polygon(['+', '.join([pp(h,cz,a,r1) for a in A]+inner)+'])'
def roof(h,cz,c,wf):
    q=f'({c}) * 0.70711'
    t=f'({c}) * 1.41421 - {f3(wf)} mm + gap_z - gap'
    o=f'{f3(-h)} mm'; z=f'{f3(cz)} mm'
    return f'polygon([[{o}, {z} - {q}], [{o}, {z} + {q}], [{o} - {q}, {z} + {q}], [{o} - ({t}), {z} + {f3(wf)} mm], [{o} - ({t}), {z} - {f3(wf)} mm], [{o} - {q}, {z} - {q}]])'
def cones(cx,h,cz,pin,rc,hc):
    return f'''  // Fat cones on the inside of the cheeks are the hinge pin.
  let pin_x = {f3(pin)} mm
  sketch pin_plan on xz({f3(h)} mm) {{
    right = polygon([[{f3(cx)} mm + pin_x + 0.5 mm, {f3(cz)} mm], [{f3(cx)} mm + pin_x + 0.5 mm, {f3(cz+rc)} mm], [{f3(cx)} mm + pin_x, {f3(cz+rc)} mm], [{f3(cx)} mm + pin_x - {f3(hc)} mm, {f3(cz+rc-hc)} mm], [{f3(cx)} mm + pin_x - {f3(hc)} mm, {f3(cz)} mm]])
    left = polygon([[{f3(cx)} mm - pin_x - 0.5 mm, {f3(cz)} mm], [{f3(cx)} mm - pin_x - 0.5 mm, {f3(cz+rc)} mm], [{f3(cx)} mm - pin_x, {f3(cz+rc)} mm], [{f3(cx)} mm - pin_x + {f3(hc)} mm, {f3(cz+rc-hc)} mm], [{f3(cx)} mm - pin_x + {f3(hc)} mm, {f3(cz)} mm]])
  }}
  pins = revolve(pin_plan, axis: x, at: {f3(cz)} mm)
'''
def dents(cx,h,cz,rc,hc):
    c,z=f3(cx),f3(cz)
    return f'''  // Cone sockets for the hinge pin, one clearance larger all round.
  let dent_r = {f3(rc)} mm + 0.414 * gap + (gap_z - gap)
  sketch dent_plan on xz({f3(h)} mm) {{
    right = polygon([[{c} mm + tongue_w / 2 + 0.3 mm, {z} mm], [{c} mm + tongue_w / 2 + 0.3 mm, {z} mm + dent_r + 0.3 mm], [{c} mm + tongue_w / 2 - {f3(hc)} mm, {z} mm + dent_r - {f3(hc)} mm], [{c} mm + tongue_w / 2 - {f3(hc)} mm, {z} mm]])
    left = polygon([[{c} mm - tongue_w / 2 - 0.3 mm, {z} mm], [{c} mm - tongue_w / 2 - 0.3 mm, {z} mm + dent_r + 0.3 mm], [{c} mm - tongue_w / 2 + {f3(hc)} mm, {z} mm + dent_r - {f3(hc)} mm], [{c} mm - tongue_w / 2 + {f3(hc)} mm, {z} mm]])
  }}
  dents = cut(dent_plan, axis: x, at: {z} mm)
'''
def cheeks(cx,h,cz,R,S,rc,groove):
    o=''
    for nm,z0,z1 in(('up',cz+rc+.5,cz+R-.35),('down',cz-R+.35,cz-rc-.5)):
        for q,sd in((1,'right'),(-1,'left')):
            sg='+' if q>0 else '-'
            if groove: b=f'{S-.3:.3f} mm'; ap=f'({S:.3f} mm + bite + 1.42 * gap)'; a,b_=z0-.35,z1+.35; op='cut'
            else: b=f'({S-.25:.3f} mm - gap)'; ap=f'({S:.3f} mm + bite)'; a,b_=z0,z1; op='extrude'
            nn=f'{"groove" if groove else "ridge"}_{nm}_{sd}'
            o+=f'''  sketch {nn}_plan on xy({(b_ if groove else a):.2f} mm) {{ vee = polygon([[{f3(cx)} mm {sg} {b}, {f3(-h)} mm - ({ap} - {b})], [{f3(cx)} mm {sg} {ap}, {f3(-h)} mm], [{f3(cx)} mm {sg} {b}, {f3(-h)} mm + ({ap} - {b})]]) }}
  {nn} = {op}({nn}_plan, {'depth: ' if groove else ''}{b_-a:.2f} mm)
'''
    return ('  // Grooves in the cheeks for the tongue\'s small ridges.\n' if groove else '  // Small ridges: loose when straight, rubbing once bent, so a pose holds.\n')+o
class Hinge:
    '''X-axis hinge. up = cup side (cheeks+cones, belongs to the upper segment), low = tongue side.
    cap: kneecap in front, bends backward.  not cap: open front, bends forward.'''
    def __init__(s,cx,h,z,R,Rc,W,wt,rc,hc,rnd,cap,stop=66,slack=2.6,bend=115,root=None):
        s.__dict__.update(locals()); s.w=(W-wt)/2-float(os.environ.get('JGAP','.30')); s.S=wt/2+float(os.environ.get('JGAP','.30'))
    def ball(s,blend=2.0): return disc(s.cx,s.h,s.z,s.Rc,s.W,s.rnd,False,blend)
    def scoop(s): return cut_(disc(s.cx,s.h,s.z,s.Rc,s.W,s.rnd,True),.15)
    def bevel_up(s,a=None):   # wedge removed from the upper limb on the folding side
        k=s.bend/2; L=30
        if s.cap: b0,b1=180-k,180+20
        else: b0,b1=k,-20
        q=lambda a:(s.h+L*math.cos(math.radians(a)),s.z+L*math.sin(math.radians(a)))
        o=[(s.h+ (s.Rc*.2)*math.cos(math.radians(b0)),s.z+(s.Rc*.2)*math.sin(math.radians(b0))),q(b0),q((b0+b1)/2),q(b1)]
        return cut_(yzslab(o,40,s.cx,.6),1.2)
    def bevel_low(s):
        k=s.bend/2; L=30
        if s.cap: b0,b1=180+k,180-20
        else: b0,b1=-k,20
        q=lambda a:(s.h+L*math.cos(math.radians(a)),s.z+L*math.sin(math.radians(a)))
        o=[(s.h+(s.Rc*.2)*math.cos(math.radians(b0)),s.z+(s.Rc*.2)*math.sin(math.radians(b0))),q(b0),q((b0+b1)/2),q(b1)]
        return cut_(yzslab(o,40,s.cx,.6),1.2)
    def upper(s,grip=GRIP):
        c=f'({f3(s.R)} mm + gap)'; far=f'{f3(s.Rc+(3 if s.cap else 6))} mm'
        if s.cap:
            a0,a1=-s.stop,-(180-s.bend/2+s.bend+5)
            rf=f'\n    roof = {roof(s.h,s.z,c,.43*s.R)}\n    way = hollow + roof + sweep'
        else:
            a0,a1=(s.root+s.bend+4 if s.root else s.bend/2+2),-(180+44+s.slack); rf='\n    way = hollow + sweep'
        o=f'''
  // Slot between the cheeks for the lower limb's tongue. {"The front stays closed: a cap that is also the end stop." if s.cap else "Its rear end is the end stop."}
  sketch slot_plan on yz({f3(s.cx)} mm) {{
    hollow = circle(r: {c}, center: [{f3(-s.h)} mm, {f3(s.z)} mm])
    sweep = {fan(s.h,s.z,a0,a1,None,far)}{rf}
  }}
  slot = cut(slot_plan, depth: {f3(s.wt)} mm + 2 * gap, both: true)
'''
        o+=cones(s.cx,s.h,s.z,s.S,s.rc,s.hc)
        if grip: o+=cheeks(s.cx,s.h,s.z,s.R,s.S,s.rc,True)
        return o
    def lower(s,grip=GRIP):
        far=f'{f3(s.Rc+1.6)} mm'
        if s.cap: arms=f'root = {fan(s.h,s.z,-s.stop-s.slack,-(180-s.bend/2-1),None,far)}\n    tongue = eye + root'
        else:
            arms=f'root = {fan(s.h,s.z,-s.bend/2-2,-150,None,far)}\n    tooth = {fan(s.h,s.z,-140,-(180+44),None,f3(s.R+1.3)+" mm")}\n    tongue = eye + root + tooth'
        o=f'''
  let tongue_w = {f3(s.wt)} mm
  // Round tongue, as deep as the limb, that turns between the cheeks.
  sketch tongue_plan on yz({f3(s.cx)} mm) {{
    eye = circle(r: {f3(s.R)} mm, center: [{f3(-s.h)} mm, {f3(s.z)} mm])
    {arms}
  }}
  tongue = extrude(tongue_plan, tongue_w, both: true)
'''
        o+=dents(s.cx,s.h,s.z,s.rc,s.hc)
        if grip: o+=cheeks(s.cx,s.h,s.z,s.R,s.S,s.rc,False)
        # first layers
        ze=s.z-math.sqrt(max(.1,(s.Rc+.25)**2-s.h**2))
        o+=f'''  // Relief at the bed, where the first layer spreads.
  sketch relief_plan on xz(0.35 mm) {{
    right = rect(0.6 mm, {f3(2.2*s.Rc)} mm, center: [{f3(s.cx)} mm + tongue_w / 2, {f3(s.z)} mm])
    left = rect(0.6 mm, {f3(2.2*s.Rc)} mm, center: [{f3(s.cx)} mm - tongue_w / 2, {f3(s.z)} mm])
    end = rect({f3(s.W+2)} mm, 0.5 mm, center: [{f3(s.cx)} mm, {f3(ze-.1)} mm]) - rect({f3(s.wt)} mm, 0.6 mm, center: [{f3(s.cx)} mm, {f3(ze-.1)} mm])
  }}
  relief = cut(relief_plan, depth: 0.6 mm)
'''
        return o
def cup(nm,cx,h,cz,r,why,flat=1.5,wide=0,grip=GRIP):
    q=nm
    BB=f'  let {q}_b = 2.7 mm\n  let {q}_y = sqrt({q}_c * {q}_c - {q}_b * {q}_b) - {q}_h' if h>r else f'  let {q}_b = sqrt({q}_c * {q}_c - {q}_h * {q}_h)\n  let {q}_y = 0 mm'
    s=f'''
  // Cup for a ball, open to the bed at the back, with a pointed roof that prints without support.
  param {q}_r = {f3(r)} mm in {f3(r-.4)}..{f3(r+.4)} mm "{why} ball radius"
  let {q}_h = {f3(h)} mm
  let {q}_c = {q}_r + gap
{BB}
  let {q}_k = {q}_c * 0.70711
  let {q}_top = -{q}_h - {q}_c * 1.41421 + {f3(flat)} mm - (gap_z - gap)
  sketch {q}_cup_plan on yz({f3(cx)} mm) {{ half = path([1 mm, {f3(cz)} mm], line([1 mm, {f3(cz)} mm + {q}_b]), line([{q}_y, {f3(cz)} mm + {q}_b]), arc([-{q}_h - {q}_k, {f3(cz)} mm + {q}_k], through: [-{q}_h, {f3(cz)} mm + {q}_c]), line([{q}_top, {f3(cz+flat)} mm]), line([{q}_top, {f3(cz)} mm])) }}
  {q}_cup = cut({q}_cup_plan, axis: x, at: {f3(cz)} mm)
'''
    if grip:
        w=f3(wide)
        s+=f'''  // Hidden groove: the ball's ring floats in it as printed, and rubs on the wall once the joint has turned.
  let {q}_t = gap + bite + 1.42 * gap
  sketch {q}_groove_plan on yz({f3(cx)} mm) {{ vee = polygon([[-{q}_h - {q}_t - {w} mm, {f3(cz)} mm + {q}_r], [-{q}_h - {w} mm, {f3(cz)} mm + {q}_r + {q}_t], [-{q}_h + {w} mm, {f3(cz)} mm + {q}_r + {q}_t], [-{q}_h + {q}_t + {w} mm, {f3(cz)} mm + {q}_r]]) }}
  {q}_groove = cut({q}_groove_plan, axis: x, at: {f3(cz)} mm)
''' if wide else f'''  // Hidden groove: the ball's ring floats in it as printed, and rubs on the wall once the joint has turned.
  let {q}_t = gap + bite + 1.42 * gap
  sketch {q}_groove_plan on yz({f3(cx)} mm) {{ vee = polygon([[-{q}_h - {q}_t, {f3(cz)} mm + {q}_r], [-{q}_h, {f3(cz)} mm + {q}_r + {q}_t], [-{q}_h + {q}_t, {f3(cz)} mm + {q}_r]]) }}
  {q}_groove = cut({q}_groove_plan, axis: x, at: {f3(cz)} mm)
'''
    return s
def footway(nm,cx,h,cz,a0,a1):   # room for the ball's small foot as the limb swings about x
    return f'''  // Shallow track in the cup for the ball's small foot.
  sketch {nm}_track_plan on yz({f3(cx)} mm) {{ track = {fan(h,cz,a0,a1,'4 mm',f3(math.hypot(h,1.7)+.3)+' mm')} }}
  {nm}_track = cut({nm}_track_plan, depth: 4.2 mm, both: true)
'''
def mouth(nm,cx,h,cz,way,al,L=12):
    q=nm
    if way in 'ud':
        sg=1 if way=='u' else -1
        return f'''  // Mouth, narrower than the ball, with room for the neck to lean.
  sketch {q}_mouth_plan on yz({f3(cx)} mm) {{ half = polygon([[{f3(-h)} mm, {f3(cz)} mm], [{f3(-h-L*math.tan(math.radians(al)))} mm, {f3(cz+sg*L)} mm], [{f3(-h)} mm, {f3(cz+sg*L)} mm]]) }}
  {q}_mouth = cut({q}_mouth_plan, axis: y, at: {f3(-h)} mm)
'''
    return f'''  // Mouth, narrower than the ball, with room for the neck to lean.
  sketch {q}_mouth_plan on xz({f3(h)} mm) {{ half = polygon([[{f3(cx)} mm, {f3(cz)} mm], [{f3(cx-L)} mm, {f3(cz+L*math.tan(math.radians(al)))} mm], [{f3(cx-L)} mm, {f3(cz)} mm]]) }}
  {q}_mouth = cut({q}_mouth_plan, axis: x, at: {f3(cz)} mm)
'''
def swing(nm,cx,h,cz,neck,up,extra=1.4,L=14):
    # slot in the xz plane from straight in (-x) up to `up` degrees; neck passes along it
    pts=[(cx,cz)]+[(cx-L*math.cos(math.radians(a)),cz+L*math.sin(math.radians(a))) for a in range(0,int(up)+1,10)]+[(cx-L*math.cos(math.radians(up)),cz+L*math.sin(math.radians(up)))]
    P2=[];
    for p in pts:
        if not P2 or math.dist(p,P2[-1])>.2: P2.append(p)
    return f'''  // Slot, narrower than the ball, that lets the limb swing out sideways.
  sketch {nm}_slot_plan on xz({f3(h)} mm) {{ fan = offset(polygon([{", ".join(V(p) for p in P2)}]), {f3(neck/2+.35)} mm) }}
  {nm}_slot = cut({nm}_slot_plan, depth: {f3(neck+extra)} mm, both: true)
'''
def ballj(nm,cx,h,cz,r,grip=GRIP):
    q=nm
    s=(f'''
  // Small foot under the ball, so that it can sit a little off the bed.
  sketch {q}_foot_plan on xz(0) {{ foot = circle(r: 1.7 mm, center: [{f3(cx)} mm, {f3(cz)} mm]) }}
  {q}_foot = extrude({q}_foot_plan, {f3(h-r+1)} mm)
''' if h>r else '')+f'''
  // Ball with a flat that sits on the bed.
  sketch {q}_plan on yz({f3(cx)} mm) {{ half = path([{f3(-h+r)} mm, {f3(cz)} mm], arc([{f3(-h-r)} mm, {f3(cz)} mm], through: [{f3(-h)} mm, {f3(cz+r)} mm])) }}
  {q} = revolve({q}_plan, axis: x, at: {f3(cz)} mm)
'''
    if grip: s+=f'''  // Low ring around it that holds a pose by friction.
  let {q}_e = gap + bite
  sketch {q}_ring_plan on yz({f3(cx)} mm) {{ vee = polygon([[{f3(-h)} mm - {q}_e - 0.3 mm, {f3(cz+r-.3)} mm], [{f3(-h)} mm, {f3(cz+r)} mm + {q}_e], [{f3(-h)} mm + {q}_e + 0.3 mm, {f3(cz+r-.3)} mm]]) }}
  {q}_ring = revolve({q}_ring_plan, axis: x, at: {f3(cz)} mm)
'''
    return s
def necky(nm,h,cx,pts):  # revolve about a z line at y=-h: pts (r,z)
    return f'''  sketch {nm}_plan on yz({f3(cx)} mm) {{ half = polygon([{", ".join(V((-h-r,z)) for r,z in pts)}]) }}
  {nm} = revolve({nm}_plan, axis: y, at: {f3(-h)} mm)
'''
def neckx(nm,h,cz,pts):  # revolve about an x line: pts (x,r)
    return f'''  sketch {nm}_plan on xz({f3(h)} mm) {{ half = polygon([{", ".join(V((x,cz+r)) for x,r in pts)}]) }}
  {nm} = revolve({nm}_plan, axis: x, at: {f3(cz)} mm)
'''

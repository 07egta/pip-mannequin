import re
p='gen/gen.py'; s=open(p).read()
def R(a,b):
    global s
    assert s.count(a)>=1,a
    s=s.replace(a,b,1)
R('''  param gap = 0.3 mm in 0.2..0.45 mm "Joint clearance"
{extra}''','''  param gap = 0.25 mm in 0.15..0.45 mm "Joint clearance, sideways"
  param gap_z = 0.32 mm in 0.2..0.5 mm "Joint clearance, under roofs"
  param bite = 0.12 mm in 0..0.3 mm "How far the grip rings press"
{extra}''')
R('  param gap = 0.3 mm in 0.2..0.45 mm "Joint clearance"\n  param arm_out','  param gap = 0.25 mm in 0.15..0.45 mm "Joint clearance, sideways"\n  param gap_z = 0.32 mm in 0.2..0.5 mm "Joint clearance, under roofs"\n  param bite = 0.12 mm in 0..0.3 mm "How far the grip rings press"\n  param arm_out')
s=s.replace('gap: gap','gap: gap, gap_z: gap_z, bite: bite')
s=re.sub(r"\n line\(\[\[.*\]\]\),",'',s)
R(" 'cut(ball([0, -12 mm, 94.4 mm], d: [1.5 mm, 3.4 mm, 6 mm]), blend: 0.3 mm)',\n",'')
s=re.sub(r"  // Round dimple.*?depth: 0.6 mm\)\n",'',s,flags=re.S)
s=re.sub(r"\n rs\(slab\(\[\(-3.*",'',s)
R("by: -0.5 mm, blend: 0.35 mm)'","by: 0.45 mm, blend: 1.1 mm)'")
# roof clearance
s=s.replace("{n}_c * 1.41421 + 0.7 mm,","{n}_c * 1.41421 + 0.7 mm - (gap_z - gap) * 1.41421,")
R("  {n}_cup = cut({n}_cup_plan, axis: x, at: {cz} mm)\n","""  {n}_cup = cut({n}_cup_plan, axis: x, at: {cz} mm)
  // Hidden groove: the ball's ring floats in it as printed, and grips the wall once the joint is turned.
  let {n}_t = gap + bite + 1.41421 * gap
  sketch {n}_groove_plan on yz({cx} mm) {{ vee = polygon([[-{n}_h - {n}_t, {cz} mm + {n}_r], [-{n}_h, {cz} mm + {n}_r + {n}_t], [-{n}_h + {n}_t, {cz} mm + {n}_r]]) }}
  {n}_groove = cut({n}_groove_plan, axis: x, at: {cz} mm)
""")
R("  {n} = revolve({n}_plan, axis: x, at: {cz} mm)\n","""  {n} = revolve({n}_plan, axis: x, at: {cz} mm)
  // Grip ring around the ball.
  let {n}_e = gap + bite
  sketch {n}_ring_plan on yz({cx} mm) {{ vee = polygon([[{-.85*r:.3f} mm - {n}_e - 0.3 mm, {cz+r-.3:.3f} mm], [{-.85*r:.3f} mm, {cz+r} mm + {n}_e], [{-.85*r:.3f} mm + {n}_e + 0.3 mm, {cz+r-.3:.3f} mm]]) }}
  {n}_ring = revolve({n}_ring_plan, axis: x, at: {cz} mm)
""")
# cheek ridges
R("def fan(h","""def cheeks(cx,h,cz,R,W,w,rc,groove):
    S=W/2-w; o=''
    for nm,z0,z1 in(('up',cz+rc+.45,cz+R-.35),('down',cz-R+.35,cz-rc-.45)):
        for q,sd in((1,'right'),(-1,'left')):
            sg='+' if q>0 else '-'
            if groove: b=f'{S-.3:.3f} mm'; ap=f'({S:.3f} mm + bite + 1.41421 * gap)'; z0_,z1_=z0-.35,z1+.35; op='cut'
            else: b=f'({S-.25:.3f} mm - gap)'; ap=f'({S:.3f} mm + bite)'; z0_,z1_=z0,z1; op='extrude'
            nn=f'{"groove" if groove else "ridge"}_{nm}_{sd}'
            o+=f'''  sketch {nn}_plan on xy({z0_:.2f} mm) {{ vee = polygon([[{cx} mm {sg} {b}, {-h} mm - ({ap} - {b})], [{cx} mm {sg} {ap}, {-h} mm], [{cx} mm {sg} {b}, {-h} mm + ({ap} - {b})]]) }}
  {nn} = {op}({nn}_plan, {'depth: ' if groove else ''}{z1_-z0_:.2f} mm{', both: true' if 0 else ''})
'''
    return ('  // Grooves in the cheeks for the tongue\\'s ridges.\\n' if groove else '  // Small ridges that click in at straight and rub once bent.\\n')+o
def fan(h""")
R("  // End stop: the tongue's tooth","{cheeks(cx,h,cz,R,W,w,rc,True)}  // End stop: the tongue's tooth")
R("  // Tooth for the end stop.","{cheeks(cx,h,cz,R,W,w,rc,False)}  // Tooth for the end stop.")
R("dent_r = {rc} mm + 0.414 * gap","dent_r = {rc} mm + 0.414 * gap + (gap_z - gap)")
s=s.replace("depth: {W-2*w:.2f} mm, both","depth: {W-2*w:.2f} mm, both")
R("width: {2*R} mm + 2 * gap) }}","width: {2*R+(.3 if sg>0 else 0)} mm + 2 * gap_z) }}")
R("80,205,R-.6,R+1.25)","81.7,205,R-.6,R+(1.15 if sg>0 else 1.25))")
R("85,105,R-.6,R+.9)","85,105,R-.6,R+(.65 if sg>0 else .9))")
R(" fold(**KN,v=1,sg=1), eye(**KN,up=6,ew=1.3),"," fold(**KN,v=1,sg=1), eye(**KN,up=6,ew=1.3), bl((8,-5.4,35),(8.6,8.9,9.6),1.6),")
R("(7.9,7.4,6)]","(8.4,7.6,6)]")
i=s.index("# foot"); j=s.index("# neck\n",i)
s=s[:i]+'''# foot
s=head('Foot',ARM)+'\\n  // Smooth boot with the ankle cup in the heel.\\n'+sculpt('body',[
 limb([(8,-3.2,3.6),(8,-6.4,3.4)],[(10.8,9,9.8),(10,8.4,8.2)]),
 limb([(8.1,-7,2.8),(8.6,-12.4,2.6),(8.6,-17.2,2.2)],[(9.4,6.4,7.4),(10.6,6.4,6),(9,5.6,4)],2.4),
],2.5)
LEAN=3
s+=socket('ankle',8,4.7,3.1,'u',50,'Ankle',7)+BED+f\'\'\'  // Sole, tipped so that the body leans {LEAN} deg forward and its weight falls mid-foot.
  sketch sole_plan on yz(0) {{ under = polygon([[4 mm, -8 mm], [4 mm, {-4*math.tan(math.radians(LEAN)):.3f} mm], [-30 mm, {30*math.tan(math.radians(LEAN)):.3f} mm], [-30 mm, -8 mm]]) }}
  sole = cut(sole_plan, depth: 60 mm, both: true)
  collar_flat = cut(above: xy(7.4 mm))
\'\'\'+fr('ankle',8,-hh(3.1),4.7)
write('foot',s)

'''+s[j:]
open(p,'w').write('import math\n'+s)

"""how much plastic joins the hip axle to the pelvis: area where the pelvis crosses a cylinder (radius r) round the flex axis, |x|<6, outside the axle; and its width just above the axle"""
import sys; from see import load; from check import man; from spec import J; import manifold3d as m3, common
c=J['hip']['c']; M=m3.Manifold
for f in sys.argv[1:] or ['fig']:
    P=man(load(common.W+f+'.pkl')['pelvis']); cyl=lambda r:M.cylinder(12,r,r,180,True).rotate((0,90,0)).translate((0,-c[1],c[2])); o=[]
    for r in(4.7,5.2,6.,7.): o.append(round((P^(cyl(r+.05)-cyl(r-.05))).volume()/.1))
    w=[(P^M.cube((12,.2,.2),True).translate((0,-h,c[2]+dz))).volume()/.04 for h,dz in((3.,4.9),(4.6,5.2),(7.,4.9),(10.,5.),(13.,2.))]; print(f,'joining area at r 4.7/5.2/6/7 mm2:',o,'widths',[round(x,1) for x in w])

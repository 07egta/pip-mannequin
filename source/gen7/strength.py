"""weakest sections next to each joint, and the sideways/forward force at the far end of the limb that would bring PLA to 50 MPa"""
import numpy as np,math; from see import load; from check import man; from spec import J
SIG=50.
def props(cs):   # area, smallest section modulus about the two axes of the cut
    A=0;mx=my=0;Ix=Iy=0
    for p in cs.to_polygons():
        x,y=np.array(p).T; X,Y=np.roll(x,-1),np.roll(y,-1); c=x*Y-X*y; A+=c.sum()/2; mx+=((x+X)*c).sum()/6; my+=((y+Y)*c).sum()/6; Ix+=((y*y+y*Y+Y*Y)*c).sum()/12; Iy+=((x*x+x*X+X*X)*c).sum()/12
    cx,cy=mx/A,my/A; b=cs.bounds(); return A,(Ix-A*cy*cy)/max(b[3]-cy,cy-b[1]),(Iy-A*cx*cx)/max(b[2]-cx,cx-b[0])
P={k:man(t) for k,t in load().items()}
def scan(part,axis,at,far,near=None,keep=None):
    q=P[part]; q=q if keep is None else q.trim_by_plane(*keep[0]).trim_by_plane(*keep[1]); w=None
    if axis=='x': q=q.rotate((0,-90,0))      # x -> z
    for a in at:
        cs=q.slice(float(a)); cs=cs if near is None else max(cs.decompose(),key=lambda c:c.area())
        if cs.area()<.5: continue
        A,Zx,Zy=props(cs); L=abs(far-a); f=SIG*min(Zx,Zy)/L
        if w is None or f<w[0]: w=(f,a,A,Zx,Zy,L)
    print(f'{part:12s} cut at {axis}={w[1]:.1f}: area {w[2]:.1f} mm2, section moduli {w[3]:.1f}/{w[4]:.1f} mm3, lever {w[5]:.0f} mm -> {w[0]:.1f} N')
c=lambda j:J[j]['c']
scan('pelvis','z',np.arange(99,105,.3),160)
scan('torso','z',np.arange(142,148,.3),160)
scan('shin_r','z',np.arange(39,46,.3),0)

keep=((( 0,0,1),c('hip')[2]-5),((0,0,-1),-(c('hip')[2]+5))); scan('pelvis','x',np.arange(2.5,5.5,.3),8.3+40,keep=keep)
keep=((( 0,0,1),c('shoulder')[2]-4.5),((0,0,-1),-(c('shoulder')[2]+4.5))); scan('torso','x',np.arange(10,13.5,.3),16.2+45,keep=keep)
scan('forearm_r','z',np.arange(96,102.5,.3),65)
for j,f in(('ankle',16.),('wrist',17.),('armtwist',49.),('legtwist',62.)):
    a,b=J[j]['stem'],J[j].get('deep',J[j]['stem']); Z=[math.pi/4*a*b*b,math.pi/4*b*a*a]; print(f'{j} stem {2*a:.1f} x {2*b:.1f}: section moduli {Z[0]:.1f}/{Z[1]:.1f} mm3 -> {SIG*Z[0]/f:.1f} N bending forward at {f:.0f} mm')

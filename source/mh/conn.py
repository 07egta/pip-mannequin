"""KASANE pin standard: one octagonal socket in every part, one loose double-ended pin."""
import math, manifold3d as m3
M=m3.Manifold; CS=m3.CrossSection
SOCKET=3.20; DEPTH=3.9; PIN=3.00; PINLEN=7.4; MOUTH=.3
ZC=83.5; SEAM=.2; BACK_Z=128.5
def octa(af): return CS.circle(af/2/math.cos(math.pi/8),8).rotate(22.5)
def socket(o,d,af=SOCKET,depth=DEPTH):
    """hole starting at point o (mesh coords x,y,z) going along unit axis d in {'+z','-z','-y'}"""
    body=M.extrude(octa(af),depth+.05).translate((0,0,-.05))
    s=(af+2*MOUTH)/af
    body+=M.extrude(octa(af),MOUTH,scale_top=(1/s,1/s)).scale((s,s,1))+M.extrude(octa(af+2*MOUTH),.05).translate((0,0,-.05))
    if d=='-z': body=body.mirror((0,0,1))
    if d=='-y': body=body.rotate((90,0,0))
    return body.translate(o)
def pin(af=PIN,length=PINLEN,c=.35):
    """pin standing on the origin along z"""
    k=(af-2*c)/af; a=M.extrude(octa(af*k),c,scale_top=(1/k,1/k)); b=M.extrude(octa(af),length-2*c).translate((0,0,c)); t=M.extrude(octa(af),c,scale_top=(k,k)).translate((0,0,length-c))
    return a+b+t

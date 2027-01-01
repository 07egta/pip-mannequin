"""hand shapes of the Dummy 13 set (copied from dummy13/build.py)"""
import math,numpy as np,manifold3d as m3,os,sys
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","..","dummy13")); from params import *
M=m3.Manifold; CS=m3.CrossSection
def box(x0,x1,h0,h1,z0,z1): return M.cube((x1-x0,h1-h0,z1-z0)).translate((x0,-h1,z0))   # h = height above bed = -y
def ball(x,z,d=BALL): return M.sphere(d/2,96).translate((x,-CENTRE_H,z)).trim_by_plane((0,-1,0),0)
def ring(x,z,socket=SOCKET):
    """C socket, centre (x,CENTRE_H,z), mouth toward +z"""
    r=socket/2; k=r/(SOCKET/2); T=RING_H/2; y=1.85; a=math.asin(y/r)
    pts=[(CHAMFER_R*k,-T),(RING_OD/2-.5,-T),(RING_OD/2,-T+.5),(RING_OD/2,T-.5),(RING_OD/2-.5,T),(CHAMFER_R*k,T)]
    pts+=[(r*math.cos(t),r*math.sin(t)) for t in np.linspace(a,-a,40)]
    s=CS([pts]).revolve(96).rotate((90,0,0))                       # axis now along y
    u,w=TIP[0]*k,TIP[1]*k
    cut=CS([[(0,0),(u,w),(LIP[0],LIP[1]),(LIP[0]+.2,7),(-LIP[0]-.2,7),(-LIP[0],LIP[1]),(-u,w)]]).extrude(8).translate((0,0,-4)).rotate((90,0,0))
    return (s-cut).translate((x,-CENTRE_H,z))
def cap(p,q,rp,rq=None):   # capsule between (x,h,z) points
    a=M.sphere(rp,48).translate((p[0],-p[1],p[2])); b=M.sphere(rq or rp,48).translate((q[0],-q[1],q[2])); return M.batch_hull([a,b])
def open_hand(side=1,socket=SOCKET):     # side=1: thumb toward -x
    f=M.batch_hull([M.sphere(1.5,48).translate((x,-1.5,z)) for x,z in((-2.0,-4.6),(2.0,-4.6),(-2.6,-8.6),(2.6,-8.6))])
    for dx,L in((-2.25,5.0),(-.75,6.0),(.75,6.3),(2.25,5.4)): f+=cap((dx,.95,-8.8),(dx*1.14,.95,-8.8-L),.88,.75)
    f+=cap((-2.2,1.3,-5.4),(-4.9,1.1,-9.6),1.15,.85)
    bore=M.sphere(socket/2+.05,64).translate((0,-CENTRE_H,0))
    h=ring(0,0,socket)+(f.trim_by_plane((0,-1,0),0)-bore)
    return h if side>0 else h.mirror((1,0,0))
def fist(side=1,socket=SOCKET):
    f=M.batch_hull([M.sphere(1.4,48).translate((x,-h,z)) for x in(-2.4,2.4) for h in(1.4,3.6) for z in(-4.7,-9.6)])
    for dx in(-1.35,0,1.35): f-=cap((dx,5.3,-7.6),(dx,4.6,-11.6),.35)
    f+=cap((-2.9,2.4,-5.6),(-1.0,4.4,-8.0),1.1)
    bore=M.sphere(socket/2+.05,64).translate((0,-CENTRE_H,0))
    h=ring(0,0,socket)+(f.trim_by_plane((0,-1,0),0)-bore)
    return h if side>0 else h.mirror((1,0,0))
def neck_down(x,zc):    # neck + ball hanging under a shoulder face at zc+NECK_L
    return box(x-NECK_W/2,x+NECK_W/2,NECK_H[0],NECK_H[1],zc,zc+NECK_L+.6)+ball(x,zc)

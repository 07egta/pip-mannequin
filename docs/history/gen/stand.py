import trimesh,numpy as np,itertools,sys
m=trimesh.load(sys.argv[1]).to_mesh(); ps=m.split(only_watertight=False)
bx=m.bounds.mean(0)
P=[]
sole=None
for q in ps:
    c=q.center_mass; v=q.vertices
    # lying: bed z=0 is the back; body z = lying y (check head is top)
    P.append((abs(q.volume),c[0]-bx[0],-c[2],c[1],v))
zmax=m.bounds[1][1]; zmin=m.bounds[0][1]
foot=min(P,key=lambda p:p[3]); head=max(P,key=lambda p:p[3])
flip = foot[0]<300 or head[0]<foot[0] and False
Z=lambda y:(y-zmin)
P=[(v,x,y,Z(z),np.c_[V[:,0]-bx[0],-V[:,2],Z(V[:,1])]) for v,x,y,z,V in P]
P.sort(key=lambda p:p[3]); print([ (round(p[0]),np.round(p[1:4],1).tolist()) for p in P])
M=sum(p[0] for p in P); com=sum(np.array(p[1:4])*p[0] for p in P)/M
print('mass g',M*1.24e-3,'COM',com.round(2))
F=[p for p in P if p[3]<8]; V=np.vstack([f[4] for f in F])
lean=np.radians(4.5)
s=V[(V[:,2]+V[:,1]*np.tan(lean))<0.06]  # on sole plane z=-y*tan
print('sole y',s[:,1].min(),s[:,1].max(),'x',np.abs(s[:,0]).min(),np.abs(s[:,0]).max())
def up(p): # tilt so sole is level: rotate about x so body leans to -y
    y,z=p; return np.array([y*np.cos(lean)-z*np.sin(lean), z*np.cos(lean)+y*np.sin(lean)])
ys=[up((a,b))[0] for a,b in s[:,1:3]]; f0,f1=min(ys),max(ys)
J=dict(ankle=(-2.6,4.7),knee=(-3.6,33.5),hip=(-2.98,61),waist=(-2.98,68.3),spine=(-2.98,82))
def seg(z,x,v): # which joints move it
    if z<8:return []
    if z<30:return['ankle']
    if 30<z<62 and v>1500 :return['ankle','knee']
    if 62<z<69:return['ankle','knee','hip']
    if 69<z<78 and abs(x)<5:return['ankle','knee','hip','waist']
    return['ankle','knee','hip','waist','spine']
def state(ang):
    # ang: + forward (toward -y), deg
    tot=np.zeros(2)
    for v,x,y,z,_ in P:
        q=np.array([y,z])
        for j in ['spine','waist','hip','knee','ankle']:
            if j in seg(z,x,v):
                a=np.radians(ang.get(j,0)); c=np.array(J[j]); d=q-c
                q=c+np.array([d[0]*np.cos(a)-d[1]*np.sin(a), d[1]*np.cos(a)+d[0]*np.sin(a)])
        tot+=v*q
    return up(tot/M)
def rep(n,ang):
    y,z=state(ang); print(f'{n}: COM {f1-y:.1f} mm ahead of heel, {y-f0:.1f} behind toe, height {z:.0f}; tip back {np.degrees(np.arctan2(f1-y,z)):.1f} front {np.degrees(np.arctan2(y-f0,z)):.1f}')
rep('nominal',{})
for d in (1,2,3): rep(f'all +{d}',{j:d for j in J}); rep(f'all -{d}',{j:-d for j in J})
pl=dict(ankle=4.8,knee=0,hip=4.3,waist=4.3,spine=4.3)
rep('untwisted fwd',{**pl,'knee':0}); rep('untwisted back',{**{k:-v for k,v in pl.items()},'knee':-3.3})
print('side tip',np.degrees(np.arctan2(np.abs(s[:,0]).max(),com[2])))
# static moments about each joint in N·mm (nominal)
g=9.81e-3*1.24e-3
for j,c in J.items():
    c2=up(c); t=0
    for v,x,y,z,_ in P:
        if j in seg(z,x,v): t+=v*g*(c2[0]-up((y,z))[0])
    print(j,'gravity moment N·mm (+ falls forward)',round(t,2))

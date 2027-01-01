import trimesh,numpy as np,matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
m=trimesh.load('work/frame.stl')
def sec(o,nrm,ax,x,y,ang,title,lim=7):
    s=m.section(plane_origin=o,plane_normal=nrm)
    d=np.array([np.cos(ang),np.sin(ang),0])
    for p in s.discrete:
        u=(p-[x,y,0])@d; k=np.abs(u)<lim; u2=np.where(k,u,np.nan); ax.plot(u2,p[:,2]+4.152,'k',lw=1)
    ax.set_xlim(-lim,lim); ax.set_ylim(-1,10); ax.set_aspect('equal'); ax.grid(True,alpha=.3); ax.set_title(title)
    ax.set_xticks(np.arange(-7,8,1)); ax.set_yticks(np.arange(0,10,1))
fig,ax=plt.subplots(2,3,figsize=(21,12))
# hand socket (-6,-38.71): mouth faces +x. vertical cuts across (y) and along (x) the mouth
sec([-6,-38.71,0],[1,0,0],ax[0,0],-6,-38.71,np.pi/2,'hand socket, cut across mouth')
sec([-6,-38.71,0],[0,1,0],ax[0,1],-6,-38.71,0,'hand socket, cut through mouth')
sec([-10.5,38.29,0],[1,0,0],ax[0,2],-10.5,38.29,np.pi/2,'chest-type socket')
sec([-16.5,32.29,0],[1,0,0],ax[1,0],-16.5,32.29,np.pi/2,'ball, neck along y')
sec([-47.2,-30.56,0],[0,1,0],ax[1,1],-47.2,-30.56,0,'forearm ball along neck',12)
sec([-59.5,37.79,0],[0,1,0],ax[1,2],-59.5,37.79,0,'other ball along neck',12)
plt.tight_layout(); plt.savefig('work/prof.png',dpi=85)
# neck diameter next to each ball
for (x,y,dx,dy) in [(-47.2,-30.56,1,0),(47.2,-30.56,-1,0),(-47.2,-19.56,1,0),(-59.5,37.79,1,0),(-16.5,32.29,0,-1),(16.5,30.29,0,-1)]:
    for t in (3.0,3.4,3.8,4.2,4.8,5.2):
        o=np.array([x+dx*t,y+dy*t,0]); s=m.section(plane_origin=o,plane_normal=[dx,dy,0])
        L=[p for p in s.discrete if np.abs((p-[o[0],o[1],-1.65])[:,:2]).max()<3.4]
        if L:
            p=max(L,key=len); lat=(p[:,:2]-o[:2])@[-dy,dx]; print((x,y),t,'width',round(float(np.ptp(lat)),2),'height',round(float(np.ptp(p[:,2])),2),'z from bed',round(float(p[:,2].min()+4.152),2),end=' | ')
    print()

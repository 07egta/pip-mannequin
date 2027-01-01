import trimesh,numpy as np,matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
m=trimesh.load('work/frame.stl')
fig,ax=plt.subplots(4,5,figsize=(20,16))
sites=[(-6,-38.71),(6,-12.71),(-49.3,5.79),(-10.5,18.29),(-16.5,32.29)]
for j,(x,y) in enumerate(sites):
    for i,z in enumerate((-4.0,-2.9,-1.65,0.0)):
        s=m.section(plane_origin=[0,0,z],plane_normal=[0,0,1]); a=ax[i,j]
        for p in s.discrete: a.plot(p[:,0],p[:,1],'k',lw=.8)
        a.set_xlim(x-7,x+7); a.set_ylim(y-7,y+7); a.set_aspect('equal'); a.set_title(f'{x},{y} z{z}'); a.grid(True,alpha=.3)
plt.tight_layout(); plt.savefig('work/sections.png',dpi=80)
# polar measurements of the C sockets
for x,y in [(-6,-38.71),(6,-38.71),(-6,-12.71),(6,-12.71),(-49.3,5.79),(-38.45,-7.56),(16.5,40.29),(-10.5,38.29)]:
    for z in (-4.0,-1.65,0.5):
        s=m.section(plane_origin=[0,0,z],plane_normal=[0,0,1])
        th=np.radians(np.arange(0,360,.5)); rin=[]; rout=[]
        segs=[(p[k],p[k+1]) for p in s.discrete for k in range(len(p)-1)]
        A=np.array([q[0][:2] for q in segs])-[x,y]; B=np.array([q[1][:2] for q in segs])-[x,y]
        for t in th:
            d=np.array([np.cos(t),np.sin(t)]); e=B-A; den=d[0]*e[:,1]-d[1]*e[:,0]
            with np.errstate(all='ignore'):
                r=(A[:,0]*e[:,1]-A[:,1]*e[:,0])/den; u=(A[:,0]*d[1]-A[:,1]*d[0])/den
            h=np.sort(r[(u>=0)&(u<=1)&(r>0)&(r<6.5)])
            rin.append(h[0] if len(h) else np.nan); rout.append(h[1] if len(h)>1 else np.nan)
        rin=np.array(rin); op=np.isnan(rin)|(rin>3.6)
        ends=[np.degrees(th[k]) for k in range(len(th)) if op[k]!=op[k-1]]
        r0=np.nanmin(rin)
        # mouth chord: closest distance between the two tips of the C
        P=np.array([[rin[k]*np.cos(th[k]),rin[k]*np.sin(th[k])] for k in range(len(th)) if not op[k]])
        tips=[]
        for k in range(len(th)):
            if op[k]!=op[k-1]:
                kk=k if not op[k] else k-1; rr=rin[max(0,kk-12):kk+12]; rr=rr[~np.isnan(rr)&(rr<3.6)]; tips.append((np.degrees(th[kk]),rin[kk]))
        print((x,y),z,'bore d',round(2*r0,3),'open arcs deg',[(round(a),round(float(b),2)) for a,b in tips],'outer r median',round(float(np.nanmedian(rout[:] if False else np.array(rout)[~op])),2))

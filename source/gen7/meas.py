import numpy as np,math
from skin import W,H,B; from spec import AO
from scipy.ndimage import map_coordinates as mc
d=np.load(W+'skin.npz'); s,lo=d['s'],d['lo']
def at(x,y,z): return mc(s,np.stack([(np.asarray(v,float)-lo[i])/H for i,v in enumerate((x,y,z))]),order=1,mode='nearest')
def sec(z,x0,x1,piv=None):
    X,Y=np.meshgrid(np.arange(x0,x1,.1),np.arange(-24,9,.1),indexing='ij'); Z=np.full(X.shape,float(z)); P=(X,Y,Z)
    if piv: t=math.radians(AO); dx,dz=X-piv[0],Z-piv[1]; P=(piv[0]+dx*math.cos(t)-dz*math.sin(t),Y,piv[1]+dx*math.sin(t)+dz*math.cos(t))
    m=at(*P)<0
    if not m.any(): return None
    w=lambda y:(lambda q:(q.min().round(1),q.max().round(1)) if len(q) else None)(X[m&(abs(Y-y)<.06)])
    return [round(float(v),1) for v in(X[m].min(),X[m].max(),Y[m].min(),Y[m].max())],'at y5:',w(5.),'y6.4:',w(6.4)
if __name__=='__main__':
    print('trunk'); [print(z,sec(z,0,14 if z>100 and z<130 else 20)) for z in range(84,160,4)]
    print('leg'); [print(z,sec(z,.3,20)) for z in range(2,86,6)]
    print('arm upright about (13.2,128.4)'); [print(z,sec(z,6 if z>118 else 9.5,26,(13.2,128.4))) for z in range(60,136,5)]

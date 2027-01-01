import numpy as np
d=np.load('/home/claude/mh/pskin.npz'); s,lo=d['s'],d['lo']; H=.3; B=5.
X,Y,Z=[lo[i]+H*np.arange(s.shape[i]) for i in range(3)]
def cross(v,a): # zero crossings
    k=np.where(np.sign(v[:-1])!=np.sign(v[1:]))[0]; return [round(float(a[i]+(a[i+1]-a[i])*v[i]/(v[i]-v[i+1])),1) for i in k]
def at(z,x=None,h=None):
    k=int(round((z-lo[2])/H))
    if x is not None: return [round(B-q,1) for q in cross(s[int(round((x-lo[0])/H)),:,k],Y)]
    return cross(s[:,int(round((B-h-lo[1])/H)),k],X)
if __name__=='__main__':
    J={k[2:]:d[k] for k in d if k.startswith('J_')}
    for n,h in(('ankle',4),('knee',5),('hip',9),('shoulder',5),('elbow',3.5),('wrist',3),('neck',6)):
        x,y,z=J[n]; print(n,J[n].round(1),'h',round(B-y,1),'x at h',h,':',[q for q in at(z,h=h) if q>-1],' h at x:',at(z,x=x))
    for z in(90,94,98,102,106,110): print(z,[q for q in at(z,h=6) if q>0][:1],at(z,x=0))
    for z in(9,12): print(z,[q for q in at(z,h=4) if q>0],at(z,x=8.9))

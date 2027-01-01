"""Lay the skin on the bed: cut it far back, where only the calves, seat, shoulder blades and skull touch, and make every layer rest on the one below."""
import numpy as np
from scipy import ndimage as nd
from scipy.interpolate import PchipInterpolator as PI
from skin import W,H,B,AO
import edt as _e
BED=5.6        # the first figure was cut at 5.0
# the line of the back from the side (z, height over the bed)
BACK=((0,0),(8,0),(13,.9),(18,.5),(23,0),(40,0),(51,0),(55,.5),(60,0),(70,0),(76,.5),(80,0),(95,0),(99,.5),(105,1.8),(110,1.1),(114,.1),(116,0),(132,0),(136,.7),(140,1.7),(143,.9),(145,.1),(147,0),(157,0),(162,.4))
def smax(a,b,k): h=np.maximum(k-np.abs(a-b),0)/k; return np.maximum(a,b)+h*h*k*.25
def sd2(f):
    m=np.ascontiguousarray(f<0); d=(_e.edt(~m)-_e.edt(m)); d=np.where(d>0,d-.5,d+.5)*H; gx,gz=np.gradient(f,H); n=f/np.maximum(np.hypot(gx,gz),.25); return np.where(np.abs(d)<H,np.clip(n,-H,H),d)
def fill(s,h0,slope=1.1,top=8.):
    k0,k1=int(round(-h0/H)),int(round((top-h0)/H)); s=s.copy(); up=sd2(s[:,k1])
    for k in range(k1-1,k0-1,-1): s[:,k]=np.minimum(s[:,k],up+slope*H); up=sd2(s[:,k])
    s[:,:k0]=s[:,k0:k0+1]; return s
# half width of the strip that may lie flat, and where its middle runs (z, x, half width): trunk, leg. Beside it the back turns up: 30 degrees at the bed, soon 45
TRUNK=((78,0,2.5),(84,0,3.8),(94,0,4.2),(104,0,3.6),(112,0,4.4),(122,0,5.),(130,0,4.6),(136,0,3.),(142,0,2.4),(149,0,3.),(156,0,2.2),(163,0,1.5))
LEG=((-3,9.1,2.4),(8,9.1,2.4),(14,9.3,1.9),(24,9.4,2.1),(36,9.,2.5),(47,8.6,2.9),(56,8.4,2.6),(68,8.5,2.8),(78,8.4,3.),(88,8.3,3.4),(97,8.3,3.))
def fade(t): t=np.clip(t,0,1); return t**3*(10-15*t+6*t*t)      # joins with equal slope and curvature
def fair(s,x,z,isarm,sz=4.5,sp=1.3):
    """class-A pass over the outer form: evens out ripples along each limb and round it, without shrinking it (what the blur takes from the large shape is given back).
    The arms hang at an angle, so they are straightened first. Head, feet, trunk and the joins at crotch and shoulder keep their own form, which is calm already."""
    def even(f,a,b):
        g=lambda q:nd.gaussian_filter(q,(b/H,b/H,a/H),mode='nearest',truncate=3.); d=np.clip(f,-7,7); q=g(d); return q+g(d-q)-d
    def win(*w): return sum(fade((z-a)/r)*fade((b-z)/r) for a,b,r in w)
    near=fade((3.5-np.abs(s))/2.)
    body_=win((12,77,5))[None,:]*(~isarm); o=s+(even(np.where(isarm[:,None,:],np.minimum(s+20,7),s),sz,sp)*near*body_[:,None,:]).astype(np.float32)
    t=np.tan(np.radians(AO)); lo=x.argmin(); R_=slice(lo,len(x)); xr=x[R_]; u=(128.4-z)*t; n=len(xr); i=np.arange(n)
    A=np.stack([np.stack([np.interp(i+u[k]/H,i,s[lo:,j,k]) for j in range(s.shape[1])],1) for k in range(s.shape[2])],2)      # straightened
    E=even(A,sz,sp)*win((58,118,5))[None,None,:]; B=np.stack([np.stack([np.interp(i-u[k]/H,i,E[:,j,k]) for j in range(s.shape[1])],1) for k in range(s.shape[2])],2)*near[lo:]*isarm[lo:,None,:]
    o[lo:]+=B.astype(np.float32); return o
def guard(x,h,z,T):
    P=np.array(T,float); u=np.clip(z,P[0,0],P[-1,0]); cx,w=[PI(P[:,0],P[:,i])(u) for i in(1,2)]; q=np.maximum(np.abs(x[:,None,None]-cx[None,None,:])-w[None,None,:],0); p=np.minimum(q,5.); f=np.where(q<5,.56*q+.044*p*p,3.9+(q-5)); return ((f-.6-h[None,:,None])*.8).astype(np.float32)
def main():
    d=np.load(W+'skin.npz'); s,lo=d['s'],d['lo']; y=lo[1]+H*np.arange(s.shape[1]); s=s[:,::-1]; off=(BED-y[::-1])[0]      # h of the first slice
    # bring the slices onto h = k*H exactly
    from scipy.ndimage import shift; n=round(off/H); s=shift(s,(0,(off-n*H)/H,0),order=1,mode='nearest'); h0=n*H; i=int(np.floor((-3-h0)/H)); s,h0=s[:,i:],h0+i*H
    s=fill(s,h0); z=lo[2]+H*np.arange(s.shape[2]); h=h0+H*np.arange(s.shape[1]); P=np.array(BACK,float); f=PI(P[:,0],P[:,1]); u=np.clip(z,0,162); b,sl=f(u),f.derivative()(u)
    s=smax(s,((b-.6)[None,None,:]-h[None,:,None])/np.sqrt(1+sl*sl)[None,None,:],.8)
    x=np.abs(lo[0]+H*np.arange(s.shape[0])); armx=13.2+np.maximum(128.4-z,0)*np.tan(np.radians(AO)); isarm=(x[:,None]>armx[None,:]-5.6)&(z[None,:]<124); isarm|=np.hypot(x[:,None]-13.2,z[None,:]-128.4)<8.1; isarm|=(x[:,None]>13.)&(z[None,:]>118)
    a=guard(x,h,z,TRUNK); b_=guard(x,h,z,LEG); a+=(9*fade((88-z)/14)).astype(np.float32); b_+=(4*fade((z-89)/17)+9*fade((z-100)/12)).astype(np.float32); g=-smax(-a,-b_,2.); g=np.where(isarm[:,None,:],-9,g); s=smax(s,g,1.)
    s=fair(s,x,z,isarm); k=int(round(-lo[0]/H)); s=nd.gaussian_filter(s,.35/H).astype(np.float32); np.savez(W+'body.npz',s=s,o=np.array([lo[0],h0,lo[2]]))
    print('body',s.shape,'bed contact half',[(int(a),round(float((s[k:,int(round(.1-h0/H)),int((a-lo[2])/H)]<0).sum()*H),1)) for a in range(4,160,8)])
if __name__=='__main__': main()

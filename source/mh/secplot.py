import sys; sys.path.insert(0,'/home/claude/mh')
from meas import *
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
Hh=B-Y
def ix(a,v): return int(round((v-a[0])/(a[1]-a[0])))
f,ax=plt.subplots(2,4,figsize=(26,15)); ax=ax.ravel()
def deco(a,xl,zl): a.set_xlim(xl);a.set_ylim(zl);a.set_aspect('equal');a.grid(alpha=.4);a.set_xticks(range(int(xl[0]),int(xl[1])+1,2));a.set_yticks(range(int(zl[0]),int(zl[1])+1,2))
def xz(a,hs,xl,zl,t):
    for h,c in zip(hs,plt.cm.viridis(np.linspace(0,.9,len(hs)))): a.contour(X,Z,s[:,ix(Y,B-h),:].T,[0],colors=[c])
    a.set_title(t+' h='+str(hs));deco(a,xl,zl)
def hz(a,xs,hl,zl,t):
    for x,c in zip(xs,plt.cm.viridis(np.linspace(0,.9,len(xs)))): a.contour(Hh[::-1],Z,s[ix(X,x),::-1,:].T,[0],colors=[c])
    a.axvline(0,color='r');a.set_title(t+' x='+str(xs));deco(a,hl,zl)
if __name__=='__main__':
    xz(ax[0],[.3,2,4,6,8,10],(0,24),(108,142),'shoulder')
    hz(ax[1],[8,10,12,14,16,18],(-2,18),(108,142),'shoulder')
    xz(ax[2],[.3,2,5,8,11],(0,16),(70,108),'hip')
    hz(ax[3],[0,4,8.7,12],(-2,18),(68,108),'hip')
    xz(ax[4],[.3,2,4,6,8,10],(0,24),(36,60),'knee/hand')
    hz(ax[5],[8.7,5,12],(-2,28),(0,60),'leg')
    hz(ax[6],[0,2,4],(-2,18),(134,162),'head')
    xz(ax[7],[.3,2,4,6],(12,28),(66,114),'arm')
    plt.tight_layout();plt.savefig('sec.png',dpi=60)

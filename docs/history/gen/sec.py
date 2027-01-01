import sys; sys.path.insert(0,'/home/claude/cad-9f56/gen5')
from tools import *
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
B,J=load(sys.argv[1])
def sec(ax,o,n,ux,uy,lim,title):
    cm=plt.cm.tab10.colors
    for k,(nm,b) in enumerate(B.items()):
        t=trimesh.Trimesh(b['p'],b['i'],process=True)
        s=t.section(plane_origin=o,plane_normal=n)
        if s is None: continue
        from matplotlib.path import Path; from matplotlib.patches import PathPatch
        V=[];C=[]
        for l in s.discrete:
            u=l@np.array(ux);v=l@np.array(uy); V+=list(zip(u,v)); C+=[Path.MOVETO]+[Path.LINETO]*(len(l)-2)+[Path.CLOSEPOLY]
        ax.add_patch(PathPatch(Path(V,C),fc=cm[k%10],ec='k',lw=.5,alpha=.75))
    ax.set_xlim(lim[0],lim[1]);ax.set_ylim(lim[2],lim[3]);ax.set_aspect('equal');ax.set_title(title,fontsize=9);ax.grid(alpha=.3)
f,a=plt.subplots(2,5,figsize=(20,9)); a=a.ravel()
X,Y,Z=(1,0,0),(0,-1,0),(0,0,1)
sec(a[0],(9.5,0,0),(1,0,0),Y,Z,(-1,16,72,98),'hip x=9.5')
sec(a[1],(0,-5.35,0),(0,1,0),X,Z,(-1,19,70,98),'hip h=5.35')
sec(a[2],(9.5,0,0),(1,0,0),Y,Z,(-1,16,30,58),'knee x=9.5')
sec(a[3],(0,-4.7,0),(0,1,0),X,Z,(1,18,32,56),'knee h=4.7')
sec(a[4],(0,0,44),(0,0,1),X,Y,(1,18,-1,14),'knee z=44')
sec(a[5],(9.5,0,0),(1,0,0),Y,Z,(-1,29,-1,20),'ankle x=9.5')
sec(a[6],(0,0,0),(1,0,0),Y,Z,(-1,16,76,112),'waist x=0')
sec(a[7],(0,-4.15,0),(0,1,0),X,Z,(0,28,94,142),'shoulder h=4.15')
sec(a[8],(20.5,0,0),(1,0,0),Y,Z,(-1,12,92,112),'elbow x=20.5')
sec(a[9],(0,0,0),(1,0,0),Y,Z,(-1,18,132,161),'neck x=0')
plt.tight_layout(); plt.savefig(sys.argv[2],dpi=75)

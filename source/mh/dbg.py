import sys; sys.path.insert(0,'/home/claude/mh')
from tools import *
import print_skin as P
def show(out='pskin.png'):
    s,lo,J=P.make(); np.savez('/home/claude/mh/pskin.npz',s=s,lo=lo,**{'J_'+k:v for k,v in J.items()})
    v,t=P.iso(s,lo); n=P.mine.norms(v,t); b={'b':dict(p=v,i=t,n=n)}
    render(b,None,[(0,2,(0,-4,80),172),(40,6,(0,-4,80),172),(90,2,(0,-4,80),172),(180,2,(0,-4,80),172)],W=400,H=900,out=out)
    render(b,None,[(0,3,(0,-5,140),46),(40,5,(0,-5,140),46),(90,2,(0,-5,140),46),(-30,2,(0,-5,120),46)],W=400,H=440,out=out.replace('.png','2.png'))
    k=(v[t].mean(1)[:,0]>16.3)&(v[t].mean(1)[:,2]<112); render({'b':dict(p=v,i=t[k],n=n)},None,[(-90,4,(22,0,86),50),(-50,4,(22,0,86),50),(0,4,(22,0,86),50),(50,4,(22,0,86),50),(90,4,(22,0,86),50)],W=300,H=440,out=out.replace('.png','3.png')); return s,lo,J
if __name__=='__main__': show()

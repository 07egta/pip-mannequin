import sys; sys.path.insert(0,'/home/claude/cad-9f56/gen6')
from tools import *
import itertools
f=sys.argv[1]; B,J=load(f)
REL={frozenset(x) for x in ()}
MS={k:man(b) for k,b in B.items()}
def clashes(T,tol=.02,only=None):
    m={}
    for k in MS:
        M=T[k]; m[k]=MS[k].transform(np.asarray(M[:3,:4],dtype=float))
    out=[]
    ks=list(MS)
    bb={k:np.array(m[k].bounding_box()).reshape(2,3) for k in ks}
    for a,b in itertools.combinations(ks,2):
        if only and not only(a,b): continue
        if (bb[a][0]>bb[b][1]).any() or (bb[b][0]>bb[a][1]).any(): continue
        v=(m[a]^m[b]).volume()
        if v>tol: out.append((a,b,round(v,2)))
    return out
def sweep(j,lo,hi,step,extra={},tol=.05,same=True):
    base=J[j]; first=None
    r=[]
    for d in np.arange(lo,hi+(.5*step if hi>lo else -.5*step),step):
        c=clashes(pose(B,J,{**extra,j:d}),tol)
        if c: return round(float(d),1),c
    return None,[]
if __name__=='__main__':
    print('as printed',clashes(pose(B,J,{}),.001))
    P='right_'
    for j,lo,hi,st,ex in [('waist#x',0,16,2,{}),('waist#x',0,-16,-2,{}),('waist#y',0,14,2,{}),('waist#z',0,90,15,{}),('neck#x',0,24,2,{}),('neck#x',0,-24,-2,{}),('neck#y',0,20,2,{}),('neck#z',0,90,15,{}),
      (P+'elbow',0,130,5,{}),(P+'elbow',0,-6,-1,{}),(P+'knee',0,130,5,{}),(P+'knee',0,-6,-.5,{}),(P+'ankle',0,80,5,{}),(P+'ankle',0,-6,-.5,{}),
      (P+'hip_swing',0,120,5,{}),(P+'hip_swing',0,-14,-1,{}),(P+'hip_out',0,60,3,{}),(P+'hip_swing',0,120,5,{P+'hip_out':20}),(P+'hip_swing',0,-30,-3,{P+'hip_out':20}),
      (P+'shoulder_swing',0,180,10,{}),(P+'shoulder_swing',0,-180,-10,{}),(P+'shoulder_out',0,100,5,{}),(P+'shoulder_out',0,-10,-1,{}),(P+'shoulder_swing',0,180,10,{P+'shoulder_out':40})]:
        print(j,'->' ,hi,ex,*sweep(j,lo,hi,st,ex))

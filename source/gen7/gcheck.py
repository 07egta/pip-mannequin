"""read the sliced file: layers, size, and whether neighbouring bodies were fused on the first layer or later"""
import sys,re,numpy as np; from common import W
from scipy import ndimage as nd
f=sys.argv[1]; S=float(sys.argv[2]) if len(sys.argv)>2 else .05; z=0; x=y=0; e=0; L={}; typ=''
for l in open(f):
    if l.startswith(';TYPE:'): typ=l[6:].strip()
    elif l.startswith(';Z:'): z=float(l[3:]); L[z]=[]
    elif l.startswith('G1') or l.startswith('G0'):
        d={a[0]:float(a[1:]) for a in l.split(';')[0].split()[1:] if len(a)>1 and a[0] in'XYE'}; X,Y=d.get('X',x),d.get('Y',y)
        if d.get('E',0)>0 and ('X' in d or 'Y' in d): L[z].append((x,y,X,Y))
        x,y=X,Y
L={k:np.array(v) for k,v in L.items() if v}; print('layers',len(L),'top',max(L))
zs=sorted(L); a=np.concatenate([L[k] for k in zs]); lo=a.reshape(-1,2).min(0)-1; n=np.ceil((a.reshape(-1,2).max(0)+1-lo)/S).astype(int)
from PIL import Image,ImageDraw
def islands(k,w=.42):
    im=Image.new('1',tuple(int(v) for v in n)); d=ImageDraw.Draw(im); r=(w)/S
    for s in L[k]: p=(s.reshape(2,2)-lo)/S; d.line([tuple(p[0]),tuple(p[1])],fill=1,width=int(round(r)))
    return np.array(im)
# bodies joined through the whole stack (each layer's blobs + overlap with the layer below): expected 19 separate bodies
par=[]
def find(i):
    while par[i]!=i: par[i]=par[par[i]]; i=par[i]
    return i
prev=None; area={}
for k in zs:
    m=islands(k); lab,c=nd.label(m); base=len(par); par+=list(range(base,base+c)); ids=np.where(lab>0,lab+base-1,-1); cnt=np.bincount(lab.ravel(),minlength=c+1)[1:]
    for i,v in enumerate(cnt): area[base+i]=v
    if prev is not None:
        q=(ids>=0)&(prev>=0); u,ct=np.unique(ids[q].astype(np.int64)*10**7+prev[q],return_counts=True)
        for v,t in zip(u,ct):
            if t*S*S>.15: par[find(int(v//10**7))]=find(int(v%10**7))
    prev=ids
V={}
for i,v in area.items(): V[find(i)]=V.get(find(i),0)+v*S*S*.16
print('separate bodies in the sliced stack:',len([v for v in V.values() if v>20]),'volumes',sorted([round(v) for v in V.values() if v>1],reverse=True))

need=int(sys.argv[3]) if len(sys.argv)>3 else None; n_=len([v for v in V.values() if v>20])
if need and n_!=need: sys.exit(f'FAILED: {need} parts went in, {n_} bodies came out: some are fused or broken')

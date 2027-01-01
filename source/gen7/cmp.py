"""silhouettes of a skin (dark) against the first figure (red line)"""
import numpy as np,trimesh,sys
from PIL import Image,ImageDraw
import shapely; from shapely.ops import unary_union
from skimage.measure import find_contours
O='/tmp/claude-0/s/553334046345/scratchpad/orig/a.stl'
def sil(m,a,S=.25):
    v=m.vertices[:,[a,2]]; f=m.faces; W=Image.new('1',(int(80/S),int(170/S))); d=ImageDraw.Draw(W)
    for t in v[f]: d.polygon([((p[0]+40)/S,(165-p[1])/S) for p in t],fill=1)
    return np.array(W)
A=trimesh.load(sys.argv[1]); B=trimesh.load(O); o=[]
for a in(0,1):
    p,q=sil(A,a),sil(B,a); im=np.full(p.shape+(3,),255,np.uint8); im[p&q]=(150,150,150); im[p&~q]=(60,110,230); im[q&~p]=(230,70,50); o.append(im)
im=np.concatenate(o,1); Image.fromarray(im).resize((im.shape[1]*3//2,im.shape[0]*3//2)).save('build/cmp.png')

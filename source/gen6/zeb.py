import sys; sys.path.insert(0,'/home/claude/cad-9f56/gen6')
from tools import *
B,J=load(sys.argv[1]); o=sys.argv[2]
V=[(0,2),(35,8),(90,2)]
a=render(B,None,V,W=420,H=900,out='/tmp/a.png'); b=render(B,None,V,W=420,H=900,out='/tmp/b.png',zebra=True)
V2=[(0,5,(0,-8,125),62),(35,8,(8,-8,125),62),(70,4,(8,-8,125),62),(0,3,(0,-8,86),62),(35,8,(4,-8,86),62)]
c=render(B,None,V2,W=504,H=504,out='/tmp/c.png'); e=render(B,None,V2,W=504,H=504,out='/tmp/d.png',zebra=True)
from PIL import Image
im=Image.new('RGB',(2520,900+1008)); im.paste(a,(0,0)); im.paste(b,(1260,0)); im.paste(c,(0,900)); im.paste(e,(0,1404)); im.resize((1890,1431)).save(o)

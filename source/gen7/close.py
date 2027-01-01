"""close-ups, front / three-quarter / back"""
import sys; sys.argv=['x']
from see import *; from PIL import Image
P=load(); n={'wr_r':(0,0,90),'wr_l':(0,0,90)}; V=lambda z,w:[(0,2,(0,-8,z),w),(35,5,(0,-8,z),w),(180,2,(0,-8,z),w)]
show(P,[n],V(122,80),WORK+'z1.png',W=620,H=620,col=False); show(P,[n],V(66,90),WORK+'z2.png',W=620,H=720,col=False)
a,b=[Image.open(WORK+f'z{i}.png') for i in(1,2)]; o=Image.new('RGB',(a.width,a.height+b.height)); o.paste(a,(0,0)); o.paste(b,(0,a.height)); o.save(WORK+'z.png')


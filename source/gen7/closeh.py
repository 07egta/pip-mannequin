"""close-ups of hand, elbow (straight and bent), nape and waist from behind"""
import sys; sys.argv=['x']
from see import *; from PIL import Image
P=load(); n={'wr_r':(0,0,90),'wr_l':(0,0,90)}; b=dict(n,el_r=90)
show(P,[n],[(90,2,(26,-5,70),26),(-60,5,(26,-5,70),26),(0,2,(22,-5,101),30),(50,10,(22,-5,101),30)],WORK+'h1.png',W=500,H=500,col=False)
show(P,[b],[(0,5,(22,-8,101),36),(60,5,(22,-8,101),36),(180,5,(22,-8,101),36)],WORK+'h2.png',W=500,H=500,col=False)
show(P,[n],[(180,5,(22,-5,101),30)],WORK+'h3.png',W=500,H=500,col=False)
show(P,[n],[(180,5,(0,-5,142),40),(140,8,(0,-5,142),40),(90,2,(0,-5,142),40),(0,2,(0,-5,142),40)],WORK+'h4.png',W=500,H=500,col=False)
o=Image.new('RGB',(2000,1500)); [o.paste(Image.open(WORK+f+'.png'),p) for f,p in(('h1',(0,0)),('h2',(0,500)),('h3',(1500,500)),('h4',(0,1000)))]; o.save(WORK+'hh.png')

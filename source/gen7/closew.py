"""close-ups of wrist, hip, ankle, neck"""
import sys; sys.argv=['x']
from see import *
P=load(); n={'wr_r':(0,0,90),'wr_l':(0,0,90)}
show(P,[n],[(0,2,(24,-5,74),34),(50,8,(24,-5,74),34),(90,2,(24,-5,74),34)],WORK+'w1.png',W=620,H=560,col=False)
show(P,[n],[(0,2,(0,-8,90),48),(35,5,(0,-8,90),48),(180,2,(0,-8,90),48)],WORK+'w2.png',W=620,H=560,col=False)
show(P,[n],[(0,2,(9,-10,10),36),(50,10,(9,-10,10),36),(180,5,(9,-10,10),36)],WORK+'w3.png',W=620,H=460,col=False)
from PIL import Image
o=Image.new('RGB',(1860,1580)); y=0
for f in('w1','w2','w3'): i=Image.open(WORK+f+'.png'); o.paste(i,(0,y)); y+=i.size[1]
o.save(WORK+'w.png')

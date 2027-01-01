import sys; sys.path.insert(0,'/home/claude/cad-9f56/gen6')
from tools import *
B,J=load(sys.argv[1]); I=[]
for a,v in [({},(0,2,(0,-8,90),36)),({},(35,5,(4,-8,90),36)),({},(180,2,(0,-6,90),36)),(dict(right_hip_swing=70,right_hip_out=5),(150,-25,(8,-6,90),34)),({},(10,5,(20.5,-6,102),16)),(dict(right_elbow=95),(-20,15,(20.5,-6,102),18)),({},(0,3,(8.5,-8,46),18)),(dict(right_knee=90),(170,5,(8,-4,48),22))]: I.append(render(B,pose(B,J,a),[v],W=480,H=480,out='/tmp/q.png'))
from PIL import Image
im=Image.new('RGB',(1920,960))
for i,x in enumerate(I): im.paste(x,(480*(i%4),480*(i//4)))
im.save(sys.argv[2])

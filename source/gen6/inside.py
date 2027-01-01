import sys; sys.path.insert(0,'/home/claude/cad-9f56/gen6')
from tools import *
B,J=load(sys.argv[1]); o=sys.argv[2]
V=[(dict(right_hip_swing=70,right_hip_out=5),(150,-25,(8,-6,90),36)),(dict(right_hip_swing=70),(-120,10,(8,-6,90),36)),(dict(right_hip_swing=70,left_hip_swing=70),(180,0,(0,-6,90),42)),
(dict(right_hip_swing=70,left_hip_swing=70),(0,-60,(0,-8,86),42)),(dict(right_knee=90),(180,5,(8,-4,48),24)),(dict(right_knee=90),(0,-30,(8,-4,48),24)),
(dict(right_ankle=45),(180,10,(9,-4,9),24)),(dict(right_ankle=45),(20,40,(9,-6,9),24)),(dict(right_elbow=95),(0,10,(20.5,-4,102),20)),(dict(right_elbow=95),(180,0,(20.5,-4,102),20)),
(dict(right_shoulder_swing=90,right_shoulder_out=35),(180,-20,(14,-5,128),34)),({'right_shoulder_swing':150,'right_shoulder_out':35},(20,-20,(14,-5,128),34))]
I=[]
for a,v in V: I.append(render(B,pose(B,J,a),[v],W=480,H=480,out='/tmp/q.png'))
from PIL import Image
im=Image.new('RGB',(480*4,480*3))
for i,x in enumerate(I): im.paste(x,(480*(i%4),480*(i//4)))
im.save(o)

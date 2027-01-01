import sys; sys.path.insert(0,'/home/claude/cad-9f56/gen6')
from tools import *
B,J=load(sys.argv[1]); o=sys.argv[2]; I=[]
both=lambda d:{f'{s}_{k}':v for k,v in d.items() for s in('right','left')}
V=[({},(0,2,(0,-6,84),42)),({},(35,6,(4,-6,84),42)),({},(0,-50,(0,-6,80),46)),({},(180,2,(0,-6,84),42)),({},(25,3,(8.6,-6,50),26)),({},(30,8,(9,-9,9),30)),
(both(dict(hip_swing=72,knee=80,hip_out=5)),(0,4,(0,-12,86),56)),(both(dict(hip_swing=72,knee=80,hip_out=5)),(38,8,(4,-12,86),60)),(both(dict(hip_swing=72,knee=80,hip_out=5)),(0,-40,(0,-12,84),56)),(both(dict(hip_out=6)),(0,2,(0,-6,60),130)),({'right_hip_swing':72,'right_knee':60},(-35,8,(0,-14,70),110)),(both(dict(hip_swing=30,hip_out=5)),(20,-15,(0,-10,80),60))]
for a,v in V: I.append(render(B,pose(B,J,a),[v],W=420,H=420,out='/tmp/q.png'))
from PIL import Image
im=Image.new('RGB',(420*6,840))
for i,x in enumerate(I): im.paste(x,(420*(i%6),420*(i//6)))
im.resize((1890,630)).save(o)

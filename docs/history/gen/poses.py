import sys; sys.path.insert(0,'/home/claude/cad-9f56/gen5')
from clash import *
def both(d): return {f'{s}_{k}':v for k,v in d.items() for s in('right','left')}
P={'座る':{**both(dict(hip_swing=88,knee=88,hip_out=6)),**both(dict(shoulder_swing=35,elbow=40))},
'片ひざ立ち':{'left_hip_swing':85,'left_knee':85,'right_hip_swing':-8,'right_knee':95,'right_ankle':35,'left_shoulder_swing':40,'left_elbow':60,'right_shoulder_swing':-15,'right_elbow':50},
'走る':{'right_hip_swing':55,'right_knee':70,'left_hip_swing':-14,'left_knee':50,'left_ankle':30,'right_shoulder_swing':-45,'right_elbow':85,'left_shoulder_swing':50,'left_elbow':85,'waist#z':-10,'neck#z':10},
'バンザイ':{**both(dict(shoulder_swing=165,shoulder_out=10,elbow=15))},
'大の字':{**both(dict(shoulder_out=65,hip_out=28))},
'腕を前へ':{**both(dict(shoulder_swing=88,elbow=10,shoulder_out=-2))},
'けり':{'right_hip_swing':85,'right_knee':5,'waist#x':8,**both(dict(shoulder_out=30,elbow=70))},
'ガッツポーズ':{'right_shoulder_swing':150,'right_elbow':80,'left_shoulder_out':10,'left_elbow':90,'left_shoulder_swing':20,'neck#x':-12,'left_hip_out':10,'right_hip_out':10}}
if __name__=='__main__':
    im=[]
    from PIL import Image
    for n,a in P.items():
        T=pose(B,J,a); print(n,clashes(T,.02))
        im.append(render(B,T,[(30,8,(0,-14,82),185)],W=380,H=520,out='/tmp/q.png'))
    o=Image.new('RGB',(380*4,1040))
    for i,x in enumerate(im): o.paste(x,(380*(i%4),520*(i//4)))
    o.save(sys.argv[2])

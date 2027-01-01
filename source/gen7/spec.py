"""All numbers of the figure: joint centres (x, h above the bed, z along the body; right side), sizes in mm, ranges in degrees."""
import os,json
SG=float(os.environ.get('GAP','.30'))        # side gap as printed
SGZ=SG+.02       # gap under roofs
BITE=float(os.environ.get('BITE','.10'))      # how far the grip bumps reach past the gap: what holds a pose
SOLE=2.5     # the sole is cut this much off square, so the figure leans its weight towards the middle of the foot
AO=12.        # arms printed this far out
J=dict(
 hip=dict(grip=(0,52,-52),c=(8.3,5.0,86.5),r=5.0,foot=1.6,R=8.8,cone=(8.9,5.9,64.,9.3),flex=(-20,100),out=(0,50),axle=((0,4.3),(1.8,4.2),(2.7,3.1),(8.3,3.1))),
 knee=dict(c=(9.7,4.3,47.4),R=7.7,eye=4.35,wt=5.4,W=10.8,rc=3.2,hc=1.6,bend=135,back=3,front=52,wf=.43),
 ankle=dict(c=(10.3,3.8,8.6),r=3.7,foot=1.05,stem=1.7,deep=2.3,clear=.3,R=6.0,bend=45,back=10,side=(-10,20),turn=6,grip=(90,42,138)),      # a ball: toes down/up, sole turned out/in, toes in/out
 wrist=dict(c=(18.3,2.65,81.5),r=2.5,foot=.7,stem=1.2,clear=.3,R=3.85,flex=25,dev=8,turn=180,grip=(90,38,142)),      # arm frame, like the elbow
 shoulder=dict(printed=AO,grip=(0,50,-50),c=(16.2,4.6,126.5),r=4.6,foot=1.6,R=7.6,swing=(-60,180),out=(5,90),axle=((0,3.7),(8.4,3.6),(9.7,2.7),(16.2,2.7)),fold=((13.3,113.),(13.0,121.))),
 armtwist=dict(c=(17.6,3.55,116.0),r=3.5,foot=1.0,stem=2.2,clear=.3,split=111.9,round=(4.1,4.85),turn=90,grip=(50,130)),      # the upper arm turns about its own length (arm frame)
 legtwist=dict(c=(8.6,5.0,68.),r=5.0,foot=1.5,stem=3.1,clear=.3,split=62.4,round=(5.9,7.2),turn=80,grip=(50,130)),      # and so does the thigh
 elbow=dict(c=(18.5,4.2,103.4),R=5.8,eye=4.3,wt=3.7,W=8.6,rc=2.0,hc=.8,bend=135,back=3,front=52,wf=.43),
 neck=dict(grip=(90,40,140),c=(0,4.3,149.),r=4.4,foot=1.6,stem=2.2,R=6.3,rim=5.7,rise=-14,nod=(-32,30),side=24,turn=80),
 waist=dict(grip=(90,45,135),c=(0,5.5,107.),r=5.6,foot=1.9,stem=3.1,R=10.5,nod=(-15,27),side=22,turn=45))
def hip_out_max(f): return 50-max(0,f-55)*.45        # the more the hip is bent, the less it opens: 50 deg standing, 30 deg at full bend
# what people have (AAOS / DVA norms, rounded; trunk = the waist's share of the spine)
HUMAN=dict(hip_flex=(-20,120),hip_out=(0,45),knee=(0,135),ankle=(-20,45),shoulder_swing=(-60,180),shoulder_out=(0,180),elbow=(0,145),neck_nod=(-45,45),neck_side=(-45,45),neck_turn=(-80,80),waist_bend=(-25,60),waist_side=(-25,25),waist_turn=(-45,45))
for k,v in json.loads(os.environ.get('SET','{}')).items(): J[k].update(v)      # trials

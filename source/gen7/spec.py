"""All numbers of the figure: joint centres (x, h above the bed, z along the body; right side), sizes in mm, ranges in degrees."""
import os,json
SG=float(os.environ.get('GAP','.30'))        # side gap as printed
SGZ=SG+.02       # gap under roofs
BITE=float(os.environ.get('BITE','.15'))      # how far the grip bumps reach past the gap: what holds a pose
SOLE=2.5     # the sole is cut this much off square, so the figure leans its weight towards the middle of the foot
AO=12.        # arms printed this far out
J=dict(
 hip=dict(grip=(0,48,-48),c=(8.0,4.35,86.5),r=4.3,foot=1.3,R=8.5,cone=(8.4,5.4,64.,9.6),flex=(-20,100),out=(0,50),axle=((0,4.3),(1.8,4.2),(2.7,3.1),(8.0,3.1))),
 knee=dict(c=(9.6,4.1,47.4),R=7.0,eye=4.1,wt=5.0,W=10.8,rc=2.9,hc=1.5,bend=135,back=3,front=52,wf=.43),
 ankle=dict(stud=0.6,toeout=16.0,c=(10.3,3.15,8.6),r=3.0,foot=.9,stem=1.65,clear=.3,R=4.9,bend=45,back=10,side=(-10,20),turn=6,grip=(25,155,62,118)),      # a ball: toes down/up, sole turned out/in, toes in/out
 wrist=dict(stud=0.55,c=(16.0,2.65,81.5),r=2.5,foot=.7,stem=1.2,clear=.3,R=3.6,flex=40,dev=12,turn=180,grip=(90,35,145)),      # arm frame, like the elbow
 shoulder=dict(printed=AO,grip=(0,50,-50),c=(13.6,4.05,126.5),r=4.0,foot=1.25,R=7.0,swing=(-60,180),out=(5,90),axle=((0,3.7),(4.4,3.6),(6.2,2.7),(13.6,2.7)),fold=((13.3,113.),(13.0,121.))),
 armtwist=dict(stud=0.6,c=(14.7,2.95,116.),r=2.85,foot=0.85,stem=1.8,clear=.3,split=111.9,round=(3.8,4.3),turn=90,grip=(25,155)),      # the upper arm turns about its own length (arm frame)
 legtwist=dict(c=(8.6,4.05,68.),r=4.0,foot=1.2,stem=2.6,clear=.3,split=62.4,round=(5.2,5.95),turn=80,grip=(22,158)),      # and so does the thigh
 elbow=dict(c=(16.1,4.0,103.4),R=5.4,eye=4.0,wt=3.4,W=8.6,rc=1.9,hc=.8,bend=135,back=3,front=52,wf=.43),
 neck=dict(stud=0.6,grip=(90,32,148),c=(0,3.85,138.2),r=3.8,foot=1.25,stem=2.0,R=5.3,rim=4.7,rise=-9,nod=(-22,18),side=18,turn=80),      # the head sits straight on the chest, its joint inside it
 waist=dict(grip=(90,28,152),c=(0,4.6,114.6),r=4.6,foot=1.35,stem=2.6,R=12.4,nod=(-19,27),side=20,turn=45))
def hip_out_max(f): return 50-max(0,f-55)*.45        # the more the hip is bent, the less it opens: 50 deg standing, 30 deg at full bend
# what people have (AAOS / DVA norms, rounded; trunk = the waist's share of the spine)
HUMAN=dict(hip_flex=(-20,120),hip_out=(0,45),knee=(0,135),ankle=(-20,45),shoulder_swing=(-60,180),shoulder_out=(0,180),elbow=(0,145),neck_nod=(-45,45),neck_side=(-45,45),neck_turn=(-80,80),waist_bend=(-25,60),waist_side=(-25,25),waist_turn=(-45,45))
for k,v in json.loads(os.environ.get('SET','{}')).items(): J[k].update(v)      # trials

"""All numbers of the figure: joint centres (x, h above the bed, z along the body; right side), sizes in mm, ranges in degrees."""
import os,json
SG=float(os.environ.get('GAP','.30'))        # side gap as printed
SGZ=SG+.02       # gap under roofs
BITE=float(os.environ.get('BITE','.15'))      # how far the grip bumps reach past the gap: what holds a pose
SOLE=2.5     # the sole is cut this much off square, so the figure leans its weight towards the middle of the foot
AO=14.        # arms printed this far out
J=dict(
 hip=dict(grip=(0,48,-48),c=(8.3,4.6,86.5),r=4.6,foot=1.4,R=7.8,cone=(8.7,5.9,64.,9.3),flex=(-20,90),out=(0,45),axle=((0,4.3),(1.8,4.2),(2.7,3.1),(8.3,3.1))),
 knee=dict(c=(8.6,4.3,47.6),R=8.3,eye=4.35,wt=5.2,W=10.8,rc=3.2,hc=1.6,bend=125,back=3,front=52,wf=.43,ring=6.3,side=1,click=15),
 ankle=dict(c=(9.1,3.5,8.4),r=3.6,foot=1.0,stem=1.75,clear=.3,R=5.75,bend=45,back=20,stop=10,hold=.25,side=(-10,20),turn=6,toeout=12,stud=.6,grip=(25,155,62,118)),      # a ball: toes down/up, sole turned out/in; printed toes out. At `stop` degrees toes up a stud (hold: its bite) meets the end of its groove: a push takes it over, on to `back`
 wrist=dict(c=(15.5,2.65,81.5),r=2.75,foot=.7,stem=1.2,clear=.3,R=4.25,flex=35,dev=10,turn=180,stud=.55,grip=(90,38,142)),      # arm frame, like the elbow
 shoulder=dict(printed=AO,grip=(0,50,-50),c=(13.2,4.7,128.4),r=4.6,foot=1.3,R=7.6,swing=(-60,180),out=(5,90),axle=((0,3.7),(4.4,3.6),(6.0,2.5),(13.2,2.5)),fold=((12.9,115.5),(13.8,124.5))),
 armtwist=dict(c=(15.1,3.2,116.5),r=3.1,foot=.9,stem=1.95,clear=.3,split=112.3,round=(4.3,4.6),turn=90,grip=(50,130)),      # the upper arm turns about its own length (arm frame)
 legtwist=dict(c=(8.5,4.3,68.),r=4.3,foot=1.3,stem=2.8,clear=.3,split=62.4,round=(5.7,6.2),turn=80,grip=(50,130)),      # and so does the thigh
 elbow=dict(c=(15.65,3.9,102.),R=7.0,eye=5.6,wt=3.5,W=8.6,rc=2.1,hc=1.,bend=115,back=3,front=52,wf=.43,ring=4.6,side=-1,click=15),
 neck=dict(grip=(90,40,140),c=(0,4.4,148.4),r=4.3,foot=1.3,stem=2.1,R=6.2,rim=5.7,rise=-24,nod=(-15,16),side=16,turn=80),
 waist=dict(grip=(90,45,135),c=(0,6.0,118.6),r=6.0,foot=1.4,stem=3.0,R=14.8,nod=(-26,18),side=18,turn=45))
def hip_out_max(f): return 45-max(0,f-55)*.4        # the more the hip is bent, the less it opens: 45 deg standing, 30 deg at full bend
# what people have (AAOS / DVA norms, rounded; trunk = the waist's share of the spine)
HUMAN=dict(hip_flex=(-20,120),hip_out=(0,45),knee=(0,135),ankle=(-20,45),shoulder_swing=(-60,180),shoulder_out=(0,180),elbow=(0,145),neck_nod=(-45,45),neck_side=(-45,45),neck_turn=(-80,80),waist_bend=(-25,60),waist_side=(-25,25),waist_turn=(-45,45))
for k,v in json.loads(os.environ.get('SET','{}')).items(): J[k].update(v)      # trials

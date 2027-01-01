import json
S=('right','left')
J=['waist_turn','waist_bend','waist_side','neck_turn','neck_nod','neck_side']+[f'{s}_{k}' for s in S for k in('shoulder_swing','shoulder_out','elbow','hip_swing','hip_out','knee','ankle')]
fr=lambda k:'grip' if not k.startswith(('waist_b','waist_s','neck_s')) else 'grip'
joints={k:{"friction":"grip","damping":"0.01 N·mm·s/deg"} for k in J}
slider={"name":"関節の固さ","id":"grip","range":["0.1 N·mm","3 N·mm"],"value":"1 N·mm","step":"0.1 N·mm","shownAs":"torque (N·mm)"}
def mv(t,d,button=None,**a):
    o=[]
    for i,(k,v) in enumerate(a.items()):
        s={"t":f"{t} s","for":f"{d} s","drive":k,"to":f"{v} deg","hand":False}
        if button and i==0: s["button"]=button
        o.append(s)
    return o
both=lambda **a:{f'{s}_{k}':v for k,v in a.items() for s in S}
plate={"shapes":[{"box":["184 mm","184 mm","6 mm"],"round":"5 mm","color":"#3a3d42","finish":"matte","at":[0,0,"-3 mm"]},{"box":["176 mm","176 mm","0.4 mm"],"color":"#54585e","finish":"frosted","at":[0,0,"-0.15 mm"]}],"at":[0,0,"6 mm"],"material":"Steel","fixed":True}
lie={"at":[0,"-80 mm","6.3 mm"],"turn":["-90 deg",0,0]}
s1=[]
s1+=mv(.4,1.0,'腕を上げる',**both(shoulder_swing=95),**both(elbow=35))
s1+=mv(1.9,.9,None,**both(shoulder_swing=0),**both(elbow=0))
s1+=mv(3.1,1.0,'足を上げる',right_hip_swing=60,right_knee=75)
s1+=mv(4.5,1.0,None,right_hip_swing=0,right_knee=0,left_hip_swing=60,left_knee=75)
s1+=mv(5.9,.9,None,left_hip_swing=0,left_knee=0)
s1+=mv(7.0,1.0,'大の字',**both(shoulder_out=45),**both(hip_out=5),neck_turn=40)
s1+=mv(8.6,1.0,None,**both(shoulder_out=10),**both(hip_out=0),neck_turn=0)
st={"right_hip_swing":-16,"left_hip_swing":-16,"right_knee":-3.4,"left_knee":-3.4,"right_ankle":-2.7,"left_ankle":-2.7,"neck_nod":2}
j2={k:{**joints[k],**({"start":f"{st[k]} deg"} if k in st else {})} for k in J}
s2=[{"t":"1.5 s","for":"0.5 s","push":["torso",0,"-8 mm","118 mm"],"force":[0,"0.012 N",0],"button":"そっと押す"},{"t":"4 s","for":"0.6 s","push":["torso",0,"-8 mm","118 mm"],"force":[0,"0.08 N",0],"button":"強く押す"}]
s3=mv(.4,1.0,'走るポーズ',right_hip_swing=50,right_knee=70,left_hip_swing=-12,left_knee=35,right_shoulder_swing=-40,left_shoulder_swing=50,**both(elbow=85),waist_turn=-14,neck_turn=14)
s3+=mv(2.4,1.0,'座る',**both(hip_swing=72),**both(knee=85),right_shoulder_swing=30,left_shoulder_swing=30,**both(elbow=40),waist_turn=0,neck_turn=0)
s3+=mv(4.4,1.0,'バンザイ',**both(hip_swing=0),**both(knee=0),**both(shoulder_swing=150),**both(shoulder_out=20),**both(elbow=10))
s3+=mv(6.4,1.0,'もどす',**both(shoulder_swing=0),**both(shoulder_out=10),**both(elbow=0))
D={"title":"Try it","show":"world","format":"4.160","physics":8,"result":"simulated","place":"workbench","joints":joints,
"camera":{"from":["-28 deg","12 deg"],"at":[0,"-15 mm","70 mm"],"span":"270 mm"},
"scenes":[
 {"title":"刷った台の上で","duration":"10 s","design":lie,"props":{"plate":plate},"camera":{"from":["-38 deg","34 deg"],"at":[0,0,"14 mm"],"span":"300 mm"},"sliders":[slider],"expect":["joint of right_knee under 3 deg","joint of left_shoulder_out under 14 deg","design stays upright"],"inputs":["155 mm <= all.zsize <= 165 mm"],"steps":s1},
 {"title":"自分で立つ","duration":"7 s","camera":{"from":["-28 deg","8 deg"],"at":[0,"-10 mm","84 mm"],"span":"330 mm"},"design":{"turn":["TILT deg",0,0]},"joints":j2,"sliders":[slider],"expect":["design tips"],"inputs":["155 mm <= all.zsize <= 165 mm"],"steps":s2},
 {"title":"ポーズをつける","duration":"8 s","design":{"fixed":True,"at":[0,0,"34 mm"]},"props":{"stand":{"material":"Acrylic","fixed":True,"at":[0,"20 mm",0],"shapes":[{"cylinder":["70 mm","4 mm"],"at":[0,0,"2 mm"],"finish":"glass","color":"#dfe6ea"},{"tube":[[0,0,"4 mm"],[0,0,"124 mm"],[0,"-18.5 mm","134 mm"]],"d":"5 mm","finish":"glass","color":"#dfe6ea","ghost":True}]}},"camera":{"from":["-28 deg","10 deg"],"at":[0,"-10 mm","105 mm"],"span":"330 mm"},"sliders":[slider],"expect":["joint of right_shoulder_swing under 5 deg"],"inputs":["155 mm <= all.zsize <= 165 mm"],"steps":s3}]}
s=json.dumps(D,ensure_ascii=False,indent=1).replace('TILT','-7.9')
open('/home/claude/cad-9f56/project/try_it.tab.txt','w').write(s)

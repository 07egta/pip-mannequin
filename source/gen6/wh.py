import sys; sys.path.insert(0,'/home/claude/cad-9f56/gen6')
from clash import *
def wh(ang,tol=.01):
    T=pose(B,J,ang); m={k:MS[k].transform(np.asarray(T[k][:3,:4],float)) for k in MS}
    for a,b,v in clashes(T,tol):
        for q in sorted((m[a]^m[b]).decompose(),key=lambda x:-x.volume())[:4]:
            bb=q.bounding_box(); print(ang,a,b,round(q.volume(),3),'x',round(bb[0],1),round(bb[3],1),'h',round(-bb[4],1),round(-bb[1],1),'z',round(bb[2],1),round(bb[5],1))
if __name__=='__main__':
    P='right_'
    for a in ({P+'hip_out':6},{P+'hip_out':12},{P+'hip_out':28},{P+'hip_swing':30},{P+'hip_swing':60},{P+'hip_swing':84},{P+'hip_swing':80,P+'hip_out':15},{P+'hip_swing':-6},{P+'shoulder_swing':40},{P+'shoulder_swing':90},{P+'shoulder_swing':170},{P+'elbow':50},{P+'knee':60}): wh(a)

import sys; from tools import render,rot,ap,WORK; import numpy as np,trimesh,math
def B_(P,ang=40):
    o={}
    for k,m in P.items():
        t=trimesh.Trimesh(m.vertices,m.faces,process=True); t=trimesh.graph.smooth_shade(t,angle=math.radians(ang))
        o[k]=dict(p=np.asarray(t.vertices),i=np.asarray(t.faces),n=np.asarray(t.vertex_normals))
    return o
Cq=np.array([8.8,-5.1,88.5])
def posed(ang): # ang {'r':(flex,out),'l':..}
    T={}
    for s,(f,o) in ang.items():
        sg=1 if s=='r' else -1; c=Cq*[sg,1,1]
        M=rot(np.array([-1.,0,0]),c,math.radians(f))@rot(np.array([0,-1.,0]),c,math.radians(o*sg))
        T['thigh_'+s]=T['shin_'+s]=T['foot_'+s]=M
    return T
def go(P,out,angs,views,W=420,H=420,ang=40):
    from PIL import Image
    B=B_(P,ang); ims=[]
    for a in angs:
        D=posed(a); T={k:D.get(k,np.eye(4)) for k in B}; ims.append(render(B,T,views,W=W,H=H,out=WORK+'t.png'))
    o=Image.new('RGB',(ims[0].width,H*len(ims)))
    for i,x in enumerate(ims): o.paste(x,(0,H*i))
    o.save(out)

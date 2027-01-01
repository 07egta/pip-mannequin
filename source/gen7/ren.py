import sys; from tools import render,rot,ap,WORK; import numpy as np,trimesh,math
def B_(P,ang=40):
    o={}
    for k,m in P.items():
        t=trimesh.Trimesh(m.vertices,m.faces,process=True); flat=(t.face_normals[:,1]>.9995)&(t.triangles[:,:,1].min(1)>-.01); F=t.faces      # the bed face is shaded as the plane it is
        u=trimesh.Trimesh(t.vertices,F[~flat],process=False); fn,ar=u.face_normals,u.area_faces; c=F[~flat].ravel(); fi=np.repeat(np.arange(len(u.faces)),3); O=np.argsort(c,kind='stable'); st=np.searchsorted(c[O],np.arange(len(t.vertices)+1)); N=np.zeros((len(c),3)); co=math.cos(math.radians(ang))
        pad=(st[1:]-st[:-1]).max(); 
        for j in range(pad):      # every corner: area-weighted mean of the faces round it that lie within the crease angle
            q=st[c]+j; ok=q<st[c+1]; g=fi[O[np.minimum(q,len(O)-1)]]; w=ok&((fn[g]*fn[fi]).sum(1)>co); N+=fn[g]*(ar[g]*w)[:,None]
        N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-12; b=F[flat].ravel(); p=np.r_[t.vertices[c],t.vertices[b]]; o[k]=dict(p=p,i=np.arange(len(p)).reshape(-1,3),n=np.r_[N,np.tile([0,1.,0],(len(b),1))])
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

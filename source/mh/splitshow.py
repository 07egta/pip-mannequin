import sys; sys.path[:0]=['/home/claude/mh','/home/claude/cad-9f56/gen5']
from tools import *; import trimesh
D='/home/claude/cad-9f56/skins/'; C_=json.load(open('/home/claude/mh/joints_cfg.json')); AO=10
def nrm(p,i,ang=35):
    m=trimesh.Trimesh(p,i,process=False); fn=m.face_normals; ar=m.area_faces; vf=[[] for _ in p]
    out=np.zeros((len(i),3,3)); import scipy.sparse as sp
    # corner normals: average of neighbours within angle
    adj=m.vertex_faces; c=math.cos(math.radians(ang))
    for a in range(3):
        nb=adj[i[:,a]]; ok=nb>=0; d=np.einsum('ijk,ik->ij',fn[nb],fn); w=ar[nb]*(ok&(d>c)); out[:,a]=(fn[nb]*w[:,:,None]).sum(1)
    out/=np.linalg.norm(out,axis=2,keepdims=True)+1e-12; return out
def bodies(D=D):
    B={}
    for nm in ('torso','pelvis','head','thigh','shin','foot','upper_arm','forearm'):
        m=trimesh.load(D+nm+'.stl',process=True); p=np.array(m.vertices); i=np.array(m.faces); n=nrm(p,i).reshape(-1,3); p=p[i].reshape(-1,3); j=np.arange(len(p)).reshape(-1,3)
        if nm in('upper_arm','forearm'):
            c=C_['shoulder']['c']; o=np.array([c[0],0,c[2]]); t=math.radians(AO); R=np.array([[math.cos(t),0,-math.sin(t)],[0,1,0],[math.sin(t),0,math.cos(t)]]); T=np.eye(4); T[:3,:3]=R; T[:3,3]=o-R@o
            p=p@T[:3,:3].T+T[:3,3]; n=n@T[:3,:3].T
        if nm in('torso','pelvis','head'): B[nm]=dict(p=p,i=j,n=n)
        else:
            B[nm+'_r']=dict(p=p,i=j,n=n); B[nm+'_l']=dict(p=p*[-1,1,1],i=j[:,::-1],n=n*[-1,1,1])
    return B
if __name__=='__main__':
    B=bodies(); a='/home/claude/mh/'
    render(B,None,[(0,4,(0,-6,80),172),(38,8,(0,-6,80),172),(90,4,(0,-6,80),172),(180,4,(0,-6,80),172)],W=430,H=950,out=a+'sp1.png')
    render(B,None,[(25,10,(4,-8,90),50),(170,5,(4,-4,90),50),(30,15,(6,-8,126),50),(40,6,(6,-8,46),30),(200,6,(6,-5,46),30),(60,20,(9,-10,8),36)],W=340,H=420,out=a+'sp2.png')
    Bg=B
    def posed(sw,out,kn):
        c=C_['hip']['c']; k=C_['knee']['c']; T={}
        for nm in B:
            M=np.eye(4)
            if nm[:-2] in('thigh','shin','foot'):
                sg=1 if nm.endswith('_r') else -1; h=np.array([sg*c[0],-c[1],c[2]]); kk=np.array([sg*k[0],-k[1],k[2]])
                M=rot(np.array([1.,0,0]),h,math.radians(-sw))@rot(np.array([0,-1.,0])*sg,h,math.radians(out))
                if nm[:-2]!='thigh': M=M@rot(np.array([1.,0,0]),kk,math.radians(kn))
            T[nm]=M
        return T
    render(B,posed(0,0,0),[(0,2,(0,-6,84),40),(35,5,(4,-6,84),40),(0,-55,(0,-6,80),44)],W=430,H=430,out=a+'sp3.png')
    render(B,posed(74,8,80),[(0,2,(0,-10,86),50),(35,8,(4,-10,86),50),(0,-45,(0,-10,86),50)],W=430,H=430,out=a+'sp4.png')
    from PIL import Image
    i=[Image.open(a+f'sp{k}.png') for k in(1,3,4)]; o=Image.new('RGB',(1720,950+430),(255,255,255)); o.paste(i[0],(0,0)); o.paste(i[1].resize((860,287)),(0,950)); o.paste(i[2].resize((860,287)),(860,950)); o.save(a+'spa.png')

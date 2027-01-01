"""stripes that run across a surface as reflected light does: kinks show a broken slope, sudden changes of width or angle show broken curvature. python3 zebra.py FIG [angle z0 z1 ...]; 0 front, 90 side, 180 back"""
import sys; A=sys.argv[1:]; sys.argv=['x']
import numpy as np,common; from see import load; from PIL import Image
def one(f,a,z0,z1,S=14,W=62):
    import trimesh
    P=load(common.W+f+'.pkl'); m=trimesh.util.concatenate([trimesh.Trimesh(t.vertices,t.faces,process=True) for t in P.values()]); n=m.vertex_normals
    t=np.radians(a); R=np.array([[np.cos(t),np.sin(t),0],[-np.sin(t),np.cos(t),0],[0,0,1]]); v=m.vertices@R.T; n=n@R.T; w,h=int(W*S),int((z1-z0)*S); px=(v[:,0]+W/2)*S; py=(z1-v[:,2])*S; d=-v[:,1]; Z=np.full((h,w),-1e9); N=np.zeros((h,w,3))
    F=m.faces; X,Y=px[F],py[F]; fc=(n[F].mean(1)[:,1]<0)&(Y.max(1)>0)&(Y.min(1)<h)&(X.max(1)>0)&(X.min(1)<w)
    for i in np.flatnonzero(fc):
        x,y=X[i],Y[i]; x0,x1=max(int(x.min()),0),min(int(x.max())+1,w-1); y0,y1=max(int(y.min()),0),min(int(y.max())+1,h-1); D=(y[1]-y[2])*(x[0]-x[2])+(x[2]-x[1])*(y[0]-y[2])
        if abs(D)<1e-9 or x1<x0 or y1<y0: continue
        q,p=np.mgrid[y0:y1+1,x0:x1+1]; a_=((y[1]-y[2])*(p-x[2])+(x[2]-x[1])*(q-y[2]))/D; b_=((y[2]-y[0])*(p-x[2])+(x[0]-x[2])*(q-y[2]))/D; c_=1-a_-b_; k=(a_>=-1e-3)&(b_>=-1e-3)&(c_>=-1e-3)
        if not k.any(): continue
        dd=a_*d[F[i,0]]+b_*d[F[i,1]]+c_*d[F[i,2]]; k&=dd>Z[y0:y1+1,x0:x1+1]; Z[y0:y1+1,x0:x1+1][k]=dd[k]; g=a_[...,None]*n[F[i,0]]+b_[...,None]*n[F[i,1]]+c_[...,None]*n[F[i,2]]; N[y0:y1+1,x0:x1+1][k]=g[k]
    N/=np.maximum(np.linalg.norm(N,axis=2,keepdims=True),1e-9); r=2*N[...,2]*-N[...,1]; s=np.sin(r*26)>0; im=np.where(Z>-1e8,np.where(s,235,25),170).astype(np.uint8); return Image.fromarray(im)
from multiprocessing import Pool
V=[float(v) for v in A[1:]] or [0,0,162,45,0,162,90,0,162,180,0,162]; V=[V[i:i+3] for i in range(0,len(V),3)]
with Pool(4) as p: ims=p.starmap(one,[(A[0],a,b,c,7 if c-b>100 else 14) for a,b,c in V])
o=Image.new('L',(sum(i.size[0]+8 for i in ims),max(i.size[1] for i in ims)),120); x=0
for i in ims: o.paste(i,(x,0)); x+=i.size[0]+8
o.save(common.W+'zebra.png')

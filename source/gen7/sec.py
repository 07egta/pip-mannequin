import sys; from see import *; from check import man; from PIL import Image,ImageDraw
def sec(P,ax,at,box,out,s=18,parts=None):
    """cut: ax 'x' -> (h,z), 'h' -> (x,z), 'z' -> (x,h); box u0,u1,v0,v1"""
    u0,u1,v0,v1=box; im=Image.new('RGB',(int((u1-u0)*s),int((v1-v0)*s)),'white'); d=ImageDraw.Draw(im); pal=dict(torso='#d8b48a',pelvis='#8ab0d8',head='#c8a0c8')
    for k,t in P.items():
        q=man(t)
        if ax=='x': q=q.rotate((0,-90,0)); m=lambda p:(-p[1],p[0]) ; w=at    # x->z
        elif ax=='h': q=q.rotate((90,0,0)); m=lambda p:(p[0],p[1]); w=at
        else: m=lambda p:(p[0],-p[1]); w=at
        if ax=='x': q=man(t).rotate((0,-90,0)); # (x,y,z)->(-z,y,x)
        if ax=='h': q=man(t).rotate((90,0,0)); # (x,y,z)->(x,-z,y)
        cs=q.slice(at if ax!='h' else -at)
        for p in cs.to_polygons():
            a=cs2=np.array(p); ar=.5*np.sum(a[:,0]*np.roll(a[:,1],-1)-np.roll(a[:,0],-1)*a[:,1])
            if ax=='x': pts=[(-y,-x) for x,y in a]
            elif ax=='h': pts=[(x,-y) for x,y in a]
            else: pts=[(x,-y) for x,y in a]
            xy=[((u-u0)*s,(v1-v)*s) for u,v in pts]; d.polygon(xy,fill=(pal.get(k,'#a8c8a0' if 'upper' in k or 'shin' in k else '#d8c8b8') if ar>0 else 'white'),outline='black')
    im.save(out); return im
def grid(ims,out): w=sum(i.width for i in ims)+10*len(ims); h=max(i.height for i in ims); o=Image.new('RGB',(w,h),'gray'); x=0
def row(ims,out):
    o=Image.new('RGB',(sum(i.width+8 for i in ims),max(i.height for i in ims)),'gray'); x=0
    for i in ims: o.paste(i,(x,0)); x+=i.width+8
    o.save(out)
if __name__=='__main__':
    P=load(); row([sec(P,'x',0.01,(-1,20,95,161),WORK+'a.png',13),sec(P,'h',5,(0,26,80,160),WORK+'b.png',11),sec(P,'x',9.7,(-1,26,-1,100),WORK+'c.png',9),sec(P,'x',18.9,(-1,12,90,135),WORK+'d.png',16)],WORK+'sec.png')

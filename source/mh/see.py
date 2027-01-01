from mh import *; from tools import render; from PIL import Image
im=[]
for g,m,w in((1,.5,.45),(.5,.5,.4),(0,.5,.4)):
    V,F,G=human(g,m,w); T=tri(quads(F,G)); P,s=fig(V,T); P[:,1]-=0
    c=(P[np.unique(T)].min(0)+P[np.unique(T)].max(0))/2
    im.append(render({'b':dict(p=P,i=T,n=norms(P,T))},None,[(0,2,(0,c[1],80),175),(90,2,(0,c[1],80),175)],W=430 if 1 else 0,H=700,out='/tmp/a.png'))
o=Image.new('RGB',(sum(i.width for i in im),700)); x=0
for i in im: o.paste(i,(x,0)); x+=i.width
o.save('see.png')

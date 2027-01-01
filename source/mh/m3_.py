from split import *
P,b=main("/tmp/sk")
def rng(m,z,h0=0,h1=30):
    q=m^box(-60,60,h0,h1,z-.05,z+.05); bb=q.bounding_box(); return [round(v,2) for v in (bb[0],bb[3],-bb[4],-bb[1])]
for z in (90,98,100,102,104,106,110,118): print('arm',z,rng(P['arm'],z),rng(P['arm'],z,3.9,4.1),rng(P['arm'],z,0,.1))
for z in (52,48,44,40,12,8,6,4): print('leg',z,rng(P['leg0'],z),rng(P['leg0'],z,3.9,4.1),rng(P['leg0'],z,0,.1))
for z in (95,88,84): print('hip',z,rng(b^box(0,60,-5,40,0,200),z)); 
print('wrist',rng(P['arm'],82))

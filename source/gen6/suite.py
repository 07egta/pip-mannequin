import sys; sys.path.insert(0,'/home/claude/cad-9f56/gen6')
from clash import *
from phys import MA
LIM={k:v[2] for k,v in J.items() if '#' not in k}
LIM.update({'waist#z':[-60,60],'neck#z':[-75,75]}); LIM={k:v for k,v in LIM.items() if not k.startswith(('waist_','neck_'))}
def rel(j,l):   # limits are given in the joint's own value; printed value is 0 except arms out 10
    o=10 if 'shoulder_out' in j else 0; return l[0]-o,l[1]-o
PAR={'pelvis':'torso','head':'torso'}
for a in 'rl': PAR.update({'upper_arm_'+a:'torso','forearm_'+a:'upper_arm_'+a,'thigh_'+a:'pelvis','shin_'+a:'thigh_'+a,'foot_'+a:'shin_'+a})
adj={frozenset(x) for x in PAR.items()}
def at(ang): 
    T=pose(B,J,ang); return {k:MS[k].transform(np.asarray(T[k][:3,:4],float)) for k in MS}
if __name__=='__main__':
    print('printed pose overlaps',clashes(pose(B,J,{}),.0005))
    # one by one, every 2 degrees over the stated range
    for j,l in LIM.items():
        if j.startswith('left'): continue
        a,b=rel(j,l); bad=[]
        for d in np.arange(a,b+.1,2 if b-a<200 else 5):
            ex={'right_shoulder_out':30} if 'shoulder_swing' in j else {}
            c=[x for x in clashes(pose(B,J,{**ex,j:float(d)}),.03)]
            if c: bad.append((round(float(d)),c[0]))
        print('range',j,(round(a,1),round(b,1)),'clean' if not bad else bad[:4])
    rng=np.random.default_rng(3); N=500; jb={}; lb={}; clean=0
    for i in range(N):
        ang={j:float(rng.uniform(*rel(j,l))) for j,l in LIM.items()}
        c=clashes(pose(B,J,ang),.05); 
        ja=[x for x in c if frozenset(x[:2]) in adj]
        if not ja: clean+=1
        for x in c:
            d=jb if frozenset(x[:2]) in adj else lb; k=x[0][:-2]+'/'+x[1][:-2] if x[1][-2]=='_' else x[0]+'/'+x[1]; d.setdefault(k,[]).append((x[2],{q:round(v) for q,v in ang.items() if x[1].split('_')[0] in q or True and 'hip' in q}))
    print('random poses',N,'joints clean in',clean); 
    for k,v in jb.items(): print('  joint',k,len(v),'worst mm3',max(v,key=lambda t:t[0]))
    print('  limb touches limb:',{k:len(v) for k,v in lb.items()})
    # captive: how far can the child be pulled before it is stopped, in 60 directions, printed pose and posed
    D=[]; g=(1+5**.5)/2
    for i in range(48): z=1-2*(i+.5)/48; p=2*math.pi*i/g; D.append((math.sqrt(1-z*z)*math.cos(p),math.sqrt(1-z*z)*math.sin(p),z))
    D+=[(1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1)]
    for nm,ang in (('printed',{}),('bent',{**{f'{s}_{k}':v for s in('right','left') for k,v in dict(hip_swing=60,knee=70,ankle=30,elbow=70,shoulder_swing=60,shoulder_out=20).items()},'waist#z':40,'neck#z':40})):
        m=at(ang)
        for ch,pa in PAR.items():
            if ch.endswith('_l'): continue
            w=0;wd=None
            for d in D:
                t=0
                while t<6:
                    t+=.15
                    if (m[ch].translate(tuple(np.array(d)*t))^m[pa]).volume()>.6: break
                if t>w: w,wd=t,d
            print('captive',nm,ch,'moves at most %.2f mm'%w,'OUT' if w>=6 else '',np.round(wd,2))

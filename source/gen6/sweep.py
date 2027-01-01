import sys; sys.path.insert(0,'/home/claude/cad-9f56/gen6')
from clash import *
import json,collections
for k,(o,a,l) in J.items(): print(k,l,end='; ')
print()
rng=np.random.default_rng(int(sys.argv[2])); N=int(sys.argv[3])
W=collections.defaultdict(list); clean=0
for i in range(N):
    A={k:float(rng.uniform(*l))-(14 if 'shoulder_out' in k else 0) for k,(o,a,l) in J.items() if '#' not in k and k not in('waist_bend','waist_side','neck_nod','neck_side')}
    for n in ('waist','neck'):
        for x in 'xyz': 
            if f'{n}#{x}' in J: A[f'{n}#{x}']=float(rng.uniform(-12,12) if (n,x)==('waist','x') else rng.uniform(-12,12) if (n,x)==('waist','y') else rng.uniform(-60,60) if (n,x)==('waist','z') else rng.uniform(-20,20) if (n,x)==('neck','x') else rng.uniform(-15,15) if x=='y' else rng.uniform(-75,75))
    c=clashes(pose(B,J,A),.5); clean+=not c
    for a,b,v in c: W[(a.replace('_l','_r') if a.endswith('_l') else a, b.replace('_l','_r') if b.endswith('_l') else b)].append((v,i,A))
print('poses',N,'no touching at all',clean)
for k,l in sorted(W.items(),key=lambda t:-len(t[1])): print(k,len(l),'max mm3',max(x[0] for x in l))

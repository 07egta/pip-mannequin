import numpy as np, json, math, sys
sys.path.insert(0,'/home/claude/cad-9f56/gen5')
D='/home/claude/mh/repo/makehuman/data/'
def base():
    V=[];F=[];G=[];g=None
    for l in open('/home/claude/mh/base.obj'):
        if l.startswith('v '): V.append([float(x) for x in l.split()[1:4]])
        elif l.startswith('g '): g=l.split()[1]
        elif l.startswith('f '): F.append([int(x.split('/')[0])-1 for x in l.split()[1:]]); G.append(g)
    return np.array(V),F,G
def target(p):
    I=[];X=[]
    for l in open(D+'targets/'+p):
        s=l.split()
        if len(s)==4 and s[0][0]!='#': I.append(int(s[0])); X.append([float(x) for x in s[1:]])
    return np.array(I),np.array(X)
def add(V,p,w):
    if w==0: return
    i,x=target(p)
    if len(i): V[i]+=w*x
def human(gender=.5,muscle=.5,weight=.5,prop=1.,extra=()):
    V,F,G=base()
    ms={'minmuscle':max(0,1-2*muscle),'averagemuscle':1-abs(2*muscle-1),'maxmuscle':max(0,2*muscle-1)}
    ws={'minweight':max(0,1-2*weight),'averageweight':1-abs(2*weight-1),'maxweight':max(0,2*weight-1)}
    for s,w in (('male',gender),('female',1-gender)):
        for r in('african','asian','caucasian'): add(V,f'macrodetails/{r}-{s}-young.target',w/3)
        for m,mw in ms.items():
            for q,qw in ws.items():
                if w*mw*qw>1e-6:
                    add(V,f'macrodetails/universal-{s}-young-{m}-{q}.target',w*mw*qw)
                    if prop: add(V,f'macrodetails/proportions/{s}-young-{m}-{q}-idealproportions.target',w*mw*qw*prop)
    for p,w in extra: add(V,p,w)
    return V,F,G
def quads(F,G,name='body'): return np.array([f if len(f)==4 else f+[f[-1]] for f,g in zip(F,G) if g==name])
def tri(Q): 
    t=np.concatenate([Q[:,[0,1,2]],Q[:,[0,2,3]]]); return t[(t[:,2]!=t[:,1])&(t[:,0]!=t[:,2])]
def norms(V,T):
    n=np.zeros_like(V); f=np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]])
    for k in range(3): np.add.at(n,T[:,k],f)
    return n/(np.linalg.norm(n,axis=1,keepdims=True)+1e-12)
def fig(V,T): # MakeHuman y up, z front -> x side, -y front, z up, 160 tall
    P=np.stack([V[:,0],-V[:,2],V[:,1]],1); u=np.unique(T); lo,hi=P[u,2].min(),P[u,2].max(); s=160/(hi-lo); P=(P-[0,0,lo])*s
    return P,s

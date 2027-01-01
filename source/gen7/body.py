from mh import *
R_=json.load(open(D+'rigs/default.mhskel')); W_=json.load(open(D+'rigs/default_weights.mhw'))['weights']
def rm(ax,a):
    ax=np.array(ax,float)/np.linalg.norm(ax); K=np.array([[0,-ax[2],ax[1]],[ax[2],0,-ax[0]],[-ax[1],ax[0],0]]); return np.eye(3)+math.sin(a)*K+(1-math.cos(a))*K@K
def align(a,b):
    a=a/np.linalg.norm(a); b=np.array(b,float)/np.linalg.norm(b); c=np.cross(a,b); s=np.linalg.norm(c)
    return np.eye(3) if s<1e-9 else rm(c,math.atan2(s,a@b))
def posed(gender=.7,muscle=.45,weight=.32,arm=8.,extra=()):
    V,F,G=human(gender,muscle,weight,extra=extra); T=tri(quads(F,G)); P,s=fig(V,T)
    J=lambda n:P[R_['joints'][n]].mean(0)
    H=lambda b:J(R_['bones'][b]['head']); E=lambda b:J(R_['bones'][b]['tail'])
    n=len(P); seg={k:np.zeros(n) for k in('thigh','shin','foot','uarm','farm1','farm2','hand')}
    for b,l in W_.items():
        if not b.endswith('.L'): continue
        k=None; q=b[:-2]
        if q.startswith('upperleg'): k='thigh'
        elif q.startswith('lowerleg'): k='shin'
        elif q.startswith(('foot','toe')): k='foot'
        elif q.startswith('upperarm'): k='uarm'
        elif q=='lowerarm01': k='farm1'
        elif q=='lowerarm02': k='farm2'
        elif q.startswith(('wrist','finger','metacarpal')): k='hand'
        if k:
            for i,w in l: seg[k][i]+=w
    hip,kn,an=H('upperleg01.L'),H('lowerleg01.L'),H('foot.L'); sh,el,wr=H('upperarm01.L'),H('lowerarm01.L'),H('wrist.L'); mid=H('finger3-1.L')
    X={}
    Rt=align(kn-hip,(0,0,-1)); X['thigh']=(Rt,hip-Rt@hip); kn2=Rt@kn+X['thigh'][1]
    Rs=align(an-kn,(0,0,-1)); X['shin']=(Rs,kn2-Rs@kn); an2=Rs@an+X['shin'][1]
    toe=E('toe2-1.L') if 'toe2-1.L' in R_['bones'] else E('foot.L'); f=toe-an; f=np.array([f[0],f[1],0]); Rf=align(f,(.1,-1,0)); X['foot']=(Rf,an2-Rf@an)
    a=math.radians(arm); d=(math.sin(a),0,-math.cos(a))
    Ru=align(el-sh,d); X['uarm']=(Ru,sh-Ru@sh); el2=Ru@el+X['uarm'][1]
    R1=align(wr-el,d); 
    # palm normal: use knuckle line (index->little) and make it point front/back
    k2,k5=H('finger2-1.L'),H('finger5-1.L'); line=R1@(k2-k5); line-=np.dot(line,d)*np.array(d); tw=math.atan2(np.dot(np.cross(line,(0,-1,0)),d),np.dot(line,(0,-1,0)))
    for k,t in(('farm1',.25),('farm2',.7),('hand',1.)):
        Rk=rm(d,tw*t)@R1
        if k=='hand': Rk=align(rm(d,tw)@R1@(mid-wr),d)@rm(d,tw)@R1
        o=el if k!='hand' else wr; o2=el2 if k!='hand' else None
        if k=='hand': o2=rm(d,tw*.7)@R1@(wr-el)+el2
        X[k]=(Rk,o2-Rk@o)
    wr2=X['hand'][0]@wr+X['hand'][1]
    left=P[:,0]>=-1e-6
    Q=P*(1-sum(seg.values()))[:,None]
    for k,(Rk,t) in X.items(): Q+=seg[k][:,None]*(P@Rk.T+t)
    # fingers side by side, a soft curl; thumb close to the palm
    HJ=lambda b:X['hand'][0]@H(b)+X['hand'][1]; EJ=lambda b:X['hand'][0]@E(b)+X['hand'][1]; dn=np.array(d)
    for k in range(1,6):
        ch=[b for b in W_ if b.startswith(f'finger{k}-') and b.endswith('.L')]; m=np.zeros(n)
        for b in ch:
            for i,w in W_[b]: m[i]+=w
        c0=HJ(f'finger{k}-1.L'); e0=EJ(f'finger{k}-3.L'); want=dn+np.array([-.10,0,0])
        if k>1: want=want+np.array([0,(k-3.5)*-.035,0])
        else: want=dn+np.array([-.16,-.30,0])
        Rk=align(e0-c0,want); Q+=m[:,None]*((Q-c0)@Rk.T+c0-Q)
    Q[~left]=P[~left]
    # mirror: find partner vertices
    from scipy.spatial import cKDTree
    base_,_,_=base(); tr=cKDTree(base_[base_[:,0]>=-1e-6]); idx=np.where(base_[:,0]>=-1e-6)[0]
    neg=np.where(base_[:,0]<-1e-6)[0]; dd,ii=tr.query(base_[neg]*[-1,1,1]); ok=dd<1e-3
    Q[neg[ok]]=Q[idx[ii[ok]]]*[-1,1,1]
    c=np.abs(base_[:,0])<1e-6; Q[c,0]=0
    JJ=dict(hip=hip,knee=kn2,ankle=an2,shoulder=sh,elbow=el2,wrist=wr2,neck=H('neck02'),head=H('head'),waist=H('spine04'),knuckle=X['hand'][0]@mid+X['hand'][1])
    return Q,T,JJ,quads(F,G),len(neg)-ok.sum()

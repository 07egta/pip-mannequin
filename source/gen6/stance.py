from phys import *
# static chain: all joints on their stops (deg). frame: y back+, forward = -y
def settle(slop=None,sole=SOLE,verbose=True):
    s=dict(STOPS); s.update(slop or {})
    ang={'waist#x':s['waist'],'neck#x':s['nod']}
    for S in('right','left'): ang.update({S+'_hip_swing':s['hip'],S+'_knee':s['knee'],S+'_ankle':s['ankle'],S+'_elbow':0})
    T=pose(B,J,ang)
    I=np.linalg.inv(T['foot_r']); a=math.radians(sole)
    Rg=rot(np.array([1.,0,0]),np.zeros(3),a)   # level the sole: lean forward
    G=Rg@I
    T={k:G@v for k,v in T.items()}
    M=sum(m for m,_,_ in MA.values()); C={k:ap(T[k],MA[k][1][None])[0] for k in MA}
    com=sum(MA[k][0]*C[k] for k in MA)/M
    f=ap(T['foot_r'],sole_pts('foot_r')); heel,toe=f[:,1].max(),f[:,1].min()
    ax=lambda j,k:ap(T[k],J[j][0][None])[0]
    up={'ankle':[k for k in MA if not k.startswith('foot')],'knee':[k for k in MA if not k.startswith(('foot','shin'))],'hip':[k for k in MA if not k.startswith(('foot','shin','thigh'))],'waist':[k for k in MA if k in('torso','head') or 'arm' in k]}
    A={'ankle':ax('right_ankle','foot_r'),'knee':ax('right_knee','shin_r'),'hip':ax('right_hip_swing','thigh_r'),'waist':ax('waist#x','pelvis')}
    r={'com_h':com[2],'heel':heel-com[1],'toe':com[1]-toe}
    for j in A:
        m=sum(MA[k][0] for k in up[j]); c=sum(MA[k][0]*C[k] for k in up[j])/m
        fwd=A[j][1]-c[1]  # weight ahead of axis (mm)
        r[j]=(-fwd if j=='hip' else fwd)
    ln=lambda k:math.degrees(math.atan2(-T[k][1,2],T[k][2,2])) if 0 else math.degrees(math.atan2((T[k][:3,:3]@[0,0,1])[1]*-1,(T[k][:3,:3]@[0,0,1])[2]))
    r['lean']={k:round(ln(k),1) for k in('shin_r','thigh_r','pelvis','torso')}
    return r,T
def show(r): print({k:(round(float(v),2) if not isinstance(v,dict) else v) for k,v in r.items()},'tip back %.1f front %.1f'%(math.degrees(math.atan2(r['heel'],r['com_h'])),math.degrees(math.atan2(r['toe'],r['com_h']))))
if __name__=='__main__':
    print('margins (+ = weight pushes joint onto its stop), mm')
    for so in (0,1,2,3): print('sole',so,end=' '); show(settle(sole=so)[0])
    for h in (-7,-9,-11,-13): print('hip',h,end=' '); show(settle({'hip':h})[0])
    print([ (k,round(v[0],1),v[1].round(1).tolist()) for k,v in MA.items()])

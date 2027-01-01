from drill import *
def tr(seed,noise,T=3,**kw):
    m=model(seed=seed,noise=noise,**kw); d=mujoco.MjData(m); a=math.radians(SOLE)
    lo0={}
    for j in range(1,m.njnt):
        n=m.joint(j).name; q=m.jnt_qposadr[j]; lo,hi=m.jnt_range[j]; lo0[n]=math.degrees(lo)
        if 'hip_swing' in n or 'knee' in n or 'ankle' in n or n=='waist#x': d.qpos[q]=lo
        if n=='neck#x': d.qpos[q]=hi
    mujoco.mj_forward(m,d); R=d.xmat[m.body('foot_r').id].reshape(3,3); b=a-math.atan2(R[2,1],R[1,1])
    d.qpos[3:7]=[math.cos(b/2),math.sin(b/2),0,0]; mujoco.mj_forward(m,d)
    foot=[g for g in range(m.ngeom) if m.geom_type[g]==2 and m.geom_size[g][0]<.001]
    d.qpos[2]-=min(d.geom_xpos[g][2] for g in foot)-.0002
    for i in range(int(T/m.opt.timestep)):
        mujoco.mj_step(m,d)
        if i%100==0:
            off={n:round(math.degrees(d.qpos[m.joint(n).qposadr[0]])-lo0[n],1) for n in lo0 if any(k in n for k in('hip_swing','knee','ankle'))}
            big={k:v for k,v in off.items() if v>8}
            if big: return round(d.time,2),{k:round(v,1) for k,v in lo0.items() if any(x in k for x in('hip_swing','knee','ankle'))},big
    return 'stands',{k:round(v,1) for k,v in lo0.items() if any(x in k for x in('hip_swing','knee','ankle'))}
for s in range(1,13): print(s,tr(s,1.))

from phys import *
def go(start=True,T=3,every=.25,**kw):
    m=model(**kw); d=mujoco.MjData(m)
    a=math.radians(SOLE)
    if start:
        for j in range(1,m.njnt):
            n=m.joint(j).name; q=m.jnt_qposadr[j]; lo,hi=m.jnt_range[j]
            if 'hip_swing' in n or 'knee' in n or 'ankle' in n: d.qpos[q]=lo
            if n=='waist#x': d.qpos[q]=lo
            if n=='neck#x': d.qpos[q]=hi
    mujoco.mj_forward(m,d)
    # level the right foot
    R=d.xmat[m.body('foot_r').id].reshape(3,3); ang=math.atan2(R[2,1],R[1,1]); b=a-ang
    d.qpos[3:7]=[math.cos(b/2),math.sin(b/2),0,0]; mujoco.mj_forward(m,d)
    foot=[g for g in range(m.ngeom) if m.geom_type[g]==2 and m.geom_size[g][0]<.001]
    d.qpos[2]-=min(d.geom_xpos[g][2] for g in foot)-.0002
    lean=lambda k:round(math.degrees(math.atan2(d.xmat[m.body(k).id].reshape(3,3)[2,1],d.xmat[m.body(k).id].reshape(3,3)[1,1])),1)
    n=int(T/m.opt.timestep)
    for i in range(n+1):
        if i%int(every/m.opt.timestep)==0:
            c=d.subtree_com[1]*1000; fp=np.array([d.geom_xpos[g] for g in foot])*1000
            print(round(d.time,2),'lean',[lean(k) for k in('foot_r','shin_r','thigh_r','pelvis','torso','head')],'com',c.round(1),'heel',round(fp[:,1].max()-c[1],1),'q',[round(math.degrees(d.qpos[m.joint(x).qposadr[0]]),1) for x in('right_ankle','right_knee','right_hip_swing','waist#x','waist#y','right_hip_out','right_elbow')],'nc',d.ncon)
        mujoco.mj_step(m,d)
if __name__=="__main__": go(start=True)

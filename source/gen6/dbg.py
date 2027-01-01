from drill import *
def tr(every=.2,T=2.4,push=None,seed=0,noise=0,**kw):
    m=model(seed=seed,noise=noise,**kw); d=mujoco.MjData(m); a=math.radians(SOLE)
    print('fl',m.dof_frictionloss[6:9], 'ranges',[ (m.joint(j).name[:12],m.jnt_range[j].round(3).tolist()) for j in (1,2,3)])
    for j in range(1,m.njnt):
        n=m.joint(j).name; q=m.jnt_qposadr[j]; lo,hi=m.jnt_range[j]
        if 'hip_swing' in n or 'knee' in n or 'ankle' in n or n=='waist#x': d.qpos[q]=lo
        if n=='neck#x': d.qpos[q]=hi
    mujoco.mj_forward(m,d); R=d.xmat[m.body('foot_r').id].reshape(3,3); b=a-math.atan2(R[2,1],R[1,1])
    d.qpos[3:7]=[math.cos(b/2),math.sin(b/2),0,0]; mujoco.mj_forward(m,d)
    foot=[g for g in range(m.ngeom) if m.geom_type[g]==2 and m.geom_size[g][0]<.001]
    d.qpos[2]-=min(d.geom_xpos[g][2] for g in foot)-.0002; tb=m.body('torso').id
    for i in range(int(T/m.opt.timestep)):
        t=i*m.opt.timestep
        if i%int(every/m.opt.timestep)==0:
            c=d.subtree_com[1]*1000; print(round(t,2),'com',c.round(1),{x[:14]:round(math.degrees(d.qpos[m.joint(x).qposadr[0]]),1) for x in('right_ankle','right_knee','right_hip_swing','left_ankle','left_knee','left_hip_swing','waist#x','waist#z','right_hip_out','left_hip_out')},'yaw')
        d.xfrc_applied[:]=0
        if push and .8<=t<.8+push[2]: d.xfrc_applied[tb,:2]=[push[0]*9.81e-6,push[1]*9.81e-6]
        mujoco.mj_step(m,d)
tr(push=(0,2,.5),fric=2.)
tr(seed=3,noise=1.)

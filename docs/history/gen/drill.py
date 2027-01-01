from phys import *
import mujoco
def stand(T=3,push=None,seed=None,noise=0,**kw):
    m=model(seed=seed or 0,noise=noise,**kw); d=mujoco.MjData(m); a=math.radians(SOLE)
    for j in range(1,m.njnt):
        n=m.joint(j).name; q=m.jnt_qposadr[j]; lo,hi=m.jnt_range[j]
        if 'hip_swing' in n or 'knee' in n or 'ankle' in n or n=='waist#x': d.qpos[q]=lo
        if n=='neck#x': d.qpos[q]=hi
    mujoco.mj_forward(m,d); R=d.xmat[m.body('foot_r').id].reshape(3,3); b=a-math.atan2(R[2,1],R[1,1])
    d.qpos[3:7]=[math.cos(b/2),math.sin(b/2),0,0]; mujoco.mj_forward(m,d)
    foot=[g for g in range(m.ngeom) if m.geom_type[g]==2 and m.geom_size[g][0]<.001]
    d.qpos[2]-=min(d.geom_xpos[g][2] for g in foot)-.0002; tb=m.body('torso').id
    for i in range(int(T/m.opt.timestep)):
        t=i*m.opt.timestep; d.xfrc_applied[:]=0
        if push and .8<=t<.8+push[2]: d.xfrc_applied[tb,:2]=[push[0]*9.81e-3,push[1]*9.81e-3]  # gram-force
        mujoco.mj_step(m,d)
    return d.xpos[m.body('head').id][2]>.12
if __name__=='__main__':
    print('stops',STOPS)
    print('zero friction, nominal:',stand())
    print('zero friction, each leg/hip stop off by random sd 1 deg (30 tries):',sum(stand(seed=i+1,noise=1.) for i in range(30)),'/30')
    print('sd 1.5:',sum(stand(seed=i+1,noise=1.5) for i in range(30)),'/30')
    for nm,ds in(('tilt so it falls back',90),('forward',-90),('sideways',0)):
        r=0
        for s in(1,2,3,4,5,6,7,8,9,10,12):
            if stand(slope=s,dslope=ds): r=s
            else: break
        print('slope ok',nm,r)
    for nm,v in(('push back',(0,1)),('push forward',(0,-1)),('push side',(1,0))):
        for fr in(0,2.0):
            r=0
            for g in(.5,1,1.5,2,3,4,5,6,8):
                if stand(push=(v[0]*g,v[1]*g,.5),fric=fr): r=g
                else: break
            print(nm,'friction',fr,'N mm: holds',r,'gf for 0.5 s at chest')

import sys; sys.path[:0]=['/home/claude/cad-9f56/gen6']
exec(open('/home/claude/cad-9f56/gen6/pack.py').read().split('# ---- figure plate')[0])
import shutil,subprocess,re
CAD=open(R+'../cadpath').read().split()
objs=[]
box=M.cube((30,41,22)).translate((10,-40,92))
for k,bite in enumerate((.03,.05,.09)):
    d=R+f'work/bite{k}'; shutil.rmtree(d,ignore_errors=True); shutil.copytree(R+'project',d)
    p=d+'/main.asm.txt'; s=open(p).read(); s=re.sub(r'param bite = [\d.]+ mm',f'param bite = {bite} mm',s); open(p,'w').write(s)
    subprocess.run(CAD+['model.export',d,json.dumps({'file':d+'.stl'})],check=True,capture_output=True)
    f=trimesh.load(d+'.stl'); ps=[]
    for s_ in f.split(only_watertight=False):
        if abs(s_.volume)<5: continue
        c=man_t(s_)^box
        if c.volume()>60 and s_.bounds[1][0]>0: ps.append(max(c.decompose(),key=lambda q:q.volume()))
    ps=sorted(ps,key=lambda p:-p.volume())[:2]
    vs=[onback(p) for p in ps]; b=np.array([v.bounding_box() for v in vs]); sh=(k*24-b[:,0].min(),-b[:,1].min(),-b[:,2].min())
    vs=[v.translate(sh) for v in vs]
    hi=max(v.bounding_box()[4] for v in vs)
    objs.append((f'elbow_friction_{k+1}',[(f'elbow{k+1}_{i}',v) for i,v in enumerate(vs)]))
    for q in range(k+1): objs.append((f'dot{k}{q}',[('dot',at(M.cylinder(.8,1,1,24),k*24+q*3,hi+3))]))
write(R+'joint_test_gap.3mf',objs)

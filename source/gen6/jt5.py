import sys; sys.path[:0]=['/home/claude/cad-9f56/gen6']
exec(open('/home/claude/cad-9f56/gen6/pack.py').read().split('# ---- figure plate')[0])
import shutil,subprocess,re
CAD=open('/home/claude/cadpath').read().split()
objs=[]; pairs=[]
box=M.cube((30,41,22)).translate((10,-40,92))
for k,gap in enumerate((.20,.25,.30,.35,.40)):
    d=R+f'work/gap{k}'; shutil.rmtree(d,ignore_errors=True); shutil.copytree(R+'project',d)
    p=d+'/main.asm.txt'; s=open(p).read()
    s,n1=re.subn(r'param gap = [\d.]+ mm',f'param gap = {gap} mm',s); s,n2=re.subn(r'param gap_z = [\d.]+ mm',f'param gap_z = {gap+.02:.2f} mm',s); assert n1 and n2
    open(p,'w').write(s)
    # hinge depths were baked for 0.30: recompute them from this clearance
    for fn in ('forearm.part.txt','upper_arm.part.txt'):
        q=d+'/'+fn; t=open(q).read()
        t=t.replace('2.100 mm',f'{1.8+gap:.3f} mm').replace('1.850 mm',f'{1.55+gap:.3f} mm').replace('1.800 mm',f'{1.5+gap:.3f} mm')
        t=re.sub(r'let pin_x = 2\.1 mm',f'let pin_x = {1.8+gap:.3f} mm',t)
        open(q,'w').write(t)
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
    print('gap',gap,'min distance between halves',round(vs[0].min_gap(vs[1],2.0),3))
    objs+= [(f'elbow_{int(gap*100)}',[(f'e{k}_{i}',v) for i,v in enumerate(vs)])]
    for q in range(k+1): objs.append((f'dot{k}{q}',[('dot',at(M.cylinder(.8,1,1,24),k*24+q*3,hi+3))]))
m=trimesh.util.concatenate([tm(v) for _,vs in objs for _,v in vs]); m.apply_translation(-m.bounds[0]); m.export('/mnt/user-data/outputs/elbow_clearance_5.stl')
print('size',m.extents.round(1).tolist(),'g',round(m.volume*1.24e-3,1),'shells',len(m.split(only_watertight=False)),'watertight',m.is_watertight)

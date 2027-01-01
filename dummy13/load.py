import re,numpy as np,trimesh
def load(p):
    s=open(p).read()
    V=np.array(re.findall(r'<vertex x="([^"]+)" y="([^"]+)" z="([^"]+)"',s),float)
    F=np.array(re.findall(r'<triangle v1="(\d+)" v2="(\d+)" v3="(\d+)"',s),int)
    return trimesh.Trimesh(V,F,process=False)
for n,i in (('frame',1),('armor',2)):
    m=load(f'/home/claude/d13_in/3D/Objects/object_{i}.model'); m.merge_vertices(); m.export(f'work/{n}.stl')
    P=m.split(only_watertight=False)
    print(n,m.extents.round(2),len(P),[ (round(float(p.volume)),p.extents.round(1).tolist()) for p in sorted(P,key=lambda p:-p.volume)][:30])

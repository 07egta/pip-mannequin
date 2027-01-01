import sys; sys.path.insert(0,'/home/claude/cad-9f56/gen6')
from clash import *
a,b=sys.argv[2:4]; ang=eval(sys.argv[4]) if len(sys.argv)>4 else {}
T=pose(B,J,ang); i=MS[a].transform(T[a][:3,:4])^MS[b].transform(T[b][:3,:4]); print(i.volume(),[round(x,2) for x in i.bounding_box()])

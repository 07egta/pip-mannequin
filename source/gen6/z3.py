import sys; sys.path.insert(0,'/home/claude/cad-9f56/gen6')
from tools import *
B,J=load(sys.argv[1]); 
im=render(B,None,[(30,5,(8.5,-8,48),22),(-30,5,(8.5,-8,48),22),(30,10,(9,-8,10),24),(-40,10,(9,-8,10),24),(-60,5,(20,-6,102),20),(0,-85,(0,-12,5),50)],W=400,H=400,out=sys.argv[2])

import sys; sys.path.insert(0,'/home/claude/cad-9f56/gen6')
from clash import *
import itertools
for a,b in itertools.combinations(MS,2):
    if a.endswith('_l') or b.endswith('_l'):
        if not (a.endswith('_r') and b.endswith('_l')): continue
    g=MS[a].min_gap(MS[b],3.0)
    if g<2.9: print(a,b,round(g,3))

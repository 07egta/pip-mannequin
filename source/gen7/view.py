import sys; from see import *
P=load(); n=dict(sh_r=(0,7),sh_l=(0,7),wr_r=(0,0,90),wr_l=(0,0,90)); V=[(90,0,(0,-8,82),172),(150,6,(0,-8,82),172),(180,0,(0,-8,82),172),(25,5,(0,-8,82),172)]
show(P,[n],V,WORK+'b.png',W=480,H=1000)
Q={k:v for k,v in P.items() if k.split('_')[0] not in('upper','humerus','forearm','hand')}; show(Q,[n],[(90,0,(0,-8,82),172),(90,0,(0,-8,112),100),(165,4,(0,-8,112),100)],WORK+'c.png',W=600,H=1000)

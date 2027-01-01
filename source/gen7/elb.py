from sec import *; import numpy as np
from see import m4,R3,Rh
P=load(); A=np.linalg.inv(m4(R3(Rh(AO),J['shoulder']['c'])))
Q={k:v.copy() for k,v in P.items() if k in('humerus_r','forearm_r','upper_arm_r')}; B=m4(R3(Fx(J['elbow']['bend']),J['elbow']['c']))
for v in Q.values(): v.apply_transform(A)
R={k:v.copy() for k,v in Q.items()}; R['forearm_r'].apply_transform(B)
row([sec(q,'x',x,(-1,16,86,116),WORK+f'a{i}.png',18) for i,(q,x) in enumerate(((Q,15.65),(Q,18.2),(R,15.65),(R,18.2)))],WORK+'sec.png')

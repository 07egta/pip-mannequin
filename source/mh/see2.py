from body import *; from tools import render
Q,T,J,qd,miss=posed(); print('unpaired',miss)
u=np.unique(T); print(Q[u].min(0).round(1),Q[u].max(0).round(1)); print({k:v.round(1).tolist() for k,v in J.items()})
c=(Q[u].min(0)+Q[u].max(0))/2
render({'b':dict(p=Q,i=T,n=norms(Q,T))},None,[(0,2,(0,c[1],80),175),(40,6,(0,c[1],80),175),(90,2,(0,c[1],80),175),(180,2,(0,c[1],80),175)],W=400,H=900,out='see2.png')

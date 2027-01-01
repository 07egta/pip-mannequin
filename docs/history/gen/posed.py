from stance import *
r,T=settle(); show(r)
render(B,T,[(0,2),(35,8),(90,2),(-60,4)],W=400,H=900,out=sys.argv[2],mm=175)

render(B,T,[(0,2,(0,-8,86),56),(35,8,(4,-10,86),56),(90,2,(0,-8,86),56),(180,2,(0,-8,86),56)],W=400,H=520,out=sys.argv[2].replace('.png','2.png'))

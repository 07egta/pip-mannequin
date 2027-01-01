"""where do two parts touch in a pose:  touch.py shin_r foot_r '{"an_r":[45,0,6]}'"""
import sys,json; import check as c; from common import FIG; from see import *
c.init(FIG); a,b,p=sys.argv[1],sys.argv[2],{k:tuple(v) if isinstance(v,list) else v for k,v in json.loads(sys.argv[3]).items()}; T=pose(p); q=c.at(a,T)^c.at(b,T)
for d in sorted(q.decompose(),key=lambda a:-a.volume())[:6]:
    B=np.array(d.bounding_box()); v=(B[:3]+B[3:])/2; print('%.3f'%d.volume(),*[(n,((np.linalg.inv(T[n])@np.r_[v,1])[:3]*[1,-1,1]).round(1).tolist()) for n in(a,b)],(B[3:]-B[:3]).round(1))

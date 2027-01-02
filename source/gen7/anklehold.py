"""the ankle's stop: overlap of shin and foot (mm3) while the toes come up, degree by degree; the step at spec ankle.stop is what has to be pushed over. python3 anklehold.py FIG"""
import sys; A=sys.argv[1:]; sys.argv=['x']
import common; from see import load,pose; from check import man
P=load(common.W+(A[0] if A else 'fig')+'.pkl'); a,b=man(P['shin_r']),man(P['foot_r'])
def v(n,s=0): T=pose({'an_r':(n,s)}); return (a.transform(T['shin_r'][:3])^b.transform(T['foot_r'][:3])).volume()
for s in(0,4): print('sole tilt',s,'toes up 0..22:',[round(v(-t,s*(1-t/23)),2) for t in range(0,23)])

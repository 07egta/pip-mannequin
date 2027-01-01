"""close-ups, front / three-quarter / back"""
import sys; sys.argv=['x']
from see import *; from PIL import Image
P=load(); n={'wr_r':(0,0,90),'wr_l':(0,0,90)}; V=lambda z,w:[(0,2,(0,-8,z),w),(35,5,(0,-8,z),w),(180,2,(0,-8,z),w)]
show(P,[dict(n,sh_r=(60,20),el_r=115,hip_l=(70,5),kn_l=100,hip_r=(0,30),an_r=(0,15),sh_l=(0,70))],[(0,2,(0,-8,82),175),(40,8,(0,-8,82),175),(150,8,(0,-8,82),175)],WORK+'zp.png',W=620,H=800,col=False)
show(P,[n],[(50,25,(8,-8,128),45),(150,12,(8,-8,128),45),(160,5,(8,-4,48),45)],WORK+'zs.png',W=620,H=560,col=False)

"""pictures for docs/images"""
import sys; from see import *; from PIL import Image
OUT=__import__('os').path.join(__import__('common').HERE,'..','..','docs','images','')
def views(P,f): show(P,[dict()],[(0,2,(0,-8,80),172),(40,5,(0,-8,80),172),(90,2,(0,-8,80),172),(150,8,(0,-8,80),172),(180,2,(0,-8,80),172)],f,W=430,H=900)
POSES=[dict(hip_r=(90,5),hip_l=(90,5),kn_r=90,kn_l=90,waist=(8,0,0),sh_r=(45,10),sh_l=(45,10),el_r=60,el_l=60),
 dict(hip_r=(95,10),hip_l=(-18,0),kn_r=120,kn_l=10,an_r=-8,sh_r=(-50,15),sh_l=(70,10),el_r=90,el_l=100,waist=(12,0,20),neck=(-10,0,-20)),
 dict(sh_r=(0,90),sh_l=(180,20),el_l=30,hip_r=(0,40),hip_l=(0,15),waist=(0,18,0),neck=(0,20,0),el_r=10),
 dict(hip_r=(100,8),hip_l=(100,8),kn_r=135,kn_l=135,an_r=-8,an_l=-8,waist=(25,0,0),neck=(-25,0,0),sh_r=(75,8),sh_l=(75,8),el_r=40,el_l=40)]
def poses(P,f):
    show(P,POSES,[(35,8,(0,-12,85),185)],WORK+'p.png',W=560,H=620); i=Image.open(WORK+'p.png'); o=Image.new('RGB',(560*4,620)); [o.paste(i.crop((0,620*k,560,620*k+620)),(560*k,0)) for k in range(4)]; o.save(f)
if __name__=='__main__': P=load(); views(P,OUT+'gen7_views.png'); poses(P,OUT+'gen7_poses.png')

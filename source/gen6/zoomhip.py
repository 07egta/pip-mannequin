import sys; sys.path.insert(0,'.')
from tools import *
B,J=load(sys.argv[1])
a=render(B,None,[(0,2,(0,-8,90),36),(35,4,(4,-8,90),36),(0,2,(9,-8,95),14)],W=600,H=600,out='/tmp/a.png'); b=render({'p':B['pelvis']},None,[(0,2,(0,-8,90),36)],W=600,H=600,out='../work/z.png')
from PIL import Image
o=Image.new('RGB',(2400,600)); o.paste(a,(0,0)); o.paste(b,(1800,0)); o.resize((1800,450)).save('../work/z.png')

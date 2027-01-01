cd /home/claude/cad-9f56/work && python3 -c "
from PIL import Image
n='$1'
a=[Image.open(f'{n}.{k}.png') for k in('full','top','mid','low','arm')]
W=1600; o=Image.new('RGB',(W,1500),(255,255,255)); o.paste(a[0],(0,0))
for i,x in enumerate(a[1:]): o.paste(x.resize((800,int(520*800/x.width))),((i%2)*800,900+(i//2)*300))
o.save('all.png')"

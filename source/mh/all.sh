cd /home/claude/mh; PYTHONPATH=/home/claude/cad-9f56/gen5 python3 dbg.py && python3 secplot.py; python3 -c "
from PIL import Image
a=[Image.open(f'/home/claude/mh/pskin{k}.png') for k in('','2','3')]
o=Image.new('RGB',(1600,900+440+440),(255,255,255)); o.paste(a[0],(0,0)); o.paste(a[1],(0,900)); o.paste(a[2],(0,1340)); o.save('/home/claude/mh/all.png')"

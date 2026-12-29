import sys
from PIL import Image
ims=[Image.open(f).convert('RGB').resize((480,272)) for f in sys.argv[2:]]; c=3 if len(ims)>2 else len(ims); r=(len(ims)+c-1)//c
o=Image.new('RGB',(482*c,274*r))
for i,m in enumerate(ims): o.paste(m,(482*(i%c),274*(i//c)))
o.save(sys.argv[1])

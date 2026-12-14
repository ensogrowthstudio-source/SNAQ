import sys
from PIL import Image
out=sys.argv[1]; files=sys.argv[2:]
ims=[Image.open(f).convert('RGB') for f in files]
h=min(i.height for i in ims); H=1400 if h>1000 else h
sc=[H/i.height for i in ims]; ims=[i.resize((int(i.width*s),H)) for i,s in zip(ims,sc)]
W=sum(i.width for i in ims)+12*(len(ims)-1)
c=Image.new('RGB',(W,H),(120,120,120)); x=0
for i in ims: c.paste(i,(x,0)); x+=i.width+12
c.save(out)

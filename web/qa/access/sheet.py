import sys,glob
from PIL import Image
o,h,*f=sys.argv[1:]; h=int(h); I=[Image.open(x).convert('RGB') for x in f]; I=[i.resize((int(i.width*h/i.height),h)) for i in I]
s=Image.new('RGB',(sum(i.width+8 for i in I),h),'#f0f'); x=0
for i in I: s.paste(i,(x,0)); x+=i.width+8
s.save(o)

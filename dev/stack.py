import sys; from PIL import Image
o,*f=sys.argv[1:]; I=[Image.open(x).convert('RGB') for x in f]; w=max(i.width for i in I); c=Image.new('RGB',(w,sum(i.height for i in I))); y=0
for i in I: c.paste(i,(0,y)); y+=i.height
c.save(o)

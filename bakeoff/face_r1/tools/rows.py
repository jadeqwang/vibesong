"""rows.py prefix : neutral front/q34/side row + expression row (front crops) for a proto_eyes.py render set."""
import sys
from PIL import Image
p=sys.argv[1]; ex=sys.argv[2].split(',') if len(sys.argv)>2 else ['neutral','half','blink','lookL','lookUp']
ims=[Image.open(f'{p}_neutral_{v}.png').convert('RGB') for v in ['front','q34','side']]
W=ims[0].width; s=Image.new('RGB',(3*W,W)); [s.paste(i,(W*k,0)) for k,i in enumerate(ims)]; s.save(f'{p}_row.png')
c=lambda im: im.crop((int(.09*W),int(.28*W),int(.91*W),int(.69*W)))
ims=[c(Image.open(f'{p}_{v}_front.png').convert('RGB')).resize((390,195)) for v in ex]
s=Image.new('RGB',(390*len(ims),195)); [s.paste(i,(390*k,0)) for k,i in enumerate(ims)]; s.save(f'{p}_expr.png')

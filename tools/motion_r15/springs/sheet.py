import sys, glob
from PIL import Image
d, v, out = sys.argv[1], sys.argv[2], sys.argv[3]; sz=int(sys.argv[4]) if len(sys.argv)>4 else 256; cols=int(sys.argv[5]) if len(sys.argv)>5 else 6
fs=sorted(glob.glob(f'{d}/{v}_*.png')); ims=[Image.open(f).resize((sz,sz)) for f in fs]
rows=(len(ims)+cols-1)//cols; W=Image.new('RGB',(sz*cols,sz*rows))
for i,im in enumerate(ims): W.paste(im,((i%cols)*sz,(i//cols)*sz))
W.save(out)

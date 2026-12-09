from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw
from am_review import txt,bg
out=Image.new('RGB',(1280,420),bg);d=ImageDraw.Draw(out)
for i,a in enumerate([0,-16]):
    name=f'eye_{a}_0.png'
    old=np.asarray(Image.open(Path('../astra_max2/audit/am49/eyes')/name).convert('RGB'))
    new=np.asarray(Image.open(Path('audit/am59/eyes')/name).convert('RGB'))
    mask=np.any(new!=old,2)
    over=new.copy();over[mask]=(.42*over[mask]+.58*np.array([36,217,182])).astype('uint8')
    for j,(title,array) in enumerate([('am59',new),('Changed pixels against am49',over)]):
        txt(d,(j*640+12,i*210+20),('Front' if a==0 else 'Three-quarter')+'  /  '+title,19,True)
        out.paste(Image.fromarray(array).crop((0,95,640,257)),(j*640,i*210+40))
out.save('audit/am59_eye_changes.png')

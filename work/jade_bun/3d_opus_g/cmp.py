import sys
from PIL import Image
r=sys.argv[1]; f='../3d_astra_f/renders/f/'; o=sys.argv[2]
V5='../../../assets/concepts/jade_turn_r2_bun/v5/'
W=Image.new('RGB',(2400,1100),'white')
for i,(d,v,box) in enumerate([(V5,'head_profile_l',(200,150,1000,700)),(f,'head_profile_l',(200,150,1000,700)),(r,'head_profile_l',(200,150,1000,700)),(V5,'head_profile_r',(50,100,850,650)),(f,'head_profile_r',(50,100,850,650)),(r,'head_profile_r',(50,100,850,650))]):
    W.paste(Image.open(d+v+'.png').convert('RGB').crop(box),(800*(i%3),550*(i//3)))
W.save(o+'_prof.png')
W=Image.new('RGB',(2560,640),'white')
for i,(d,v) in enumerate([(V5,'head_front'),(f,'head_front'),(r,'head_front'),(f,'rear34_l'),(r,'rear34_l')]):
    W.paste(Image.open(d+v+'.png').convert('RGB').resize((512,640)),(512*i,0))
W.save(o+'_fr.png')

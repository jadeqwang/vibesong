"""Square-pad the v5 bun drawings (drawings only) into gen3d inputs/<tag>/grey/<view>.png for tools/sprites/gen3d_fal.py.
View naming (gen3d convention): left = her left side visible = she faces image-left."""
import sys
from PIL import Image
ROOT='/home/jade/Documents/vibesong'; V5=ROOT+'/assets/concepts/jade_turn_r2_bun/v5'
MAP={'front':'head_front','back':'head_back','left':'head_profile_l','right':'head_profile_r','left_front':'head_q34_l','right_front':'head_q34_r'}
tag=sys.argv[1] if len(sys.argv)>1 else 'bun3d_v5'
import os
d=f'{ROOT}/engine/out/review/chars3d_r7/gen3d/inputs/{tag}/grey'; os.makedirs(d,exist_ok=True)
for k,v in MAP.items():
    im=Image.open(f'{V5}/{v}.png').convert('RGB'); bg=im.getpixel((4,4))
    c=Image.new('RGB',(1280,1280),bg); c.paste(im,((1280-im.width)//2,0)); c.save(f'{d}/{k}.png')
print(d)

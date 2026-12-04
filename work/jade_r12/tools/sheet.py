import sys
from PIL import Image
d=sys.argv[1]
n=['face_front','face_q34','face_side','expr_sing','expr_smile','expr_blink','expr_O']
S=480
s=Image.new('RGB',(S*4,S*2),'white')
for i,f in enumerate(n): s.paste(Image.open(f'{d}/{f}.png').resize((S,S),Image.LANCZOS),((i%4)*S,(i//4)*S))
r=Image.open('/home/jade/Documents/vibesong/work/jade_r12/ref/h2_face_chart.png').resize((S,S)); s.paste(r,(3*S,S))
s.save(f'{d}/sheet.jpg',quality=88)

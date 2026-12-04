import sys
from PIL import Image
d=sys.argv[1]; R='/home/jade/Documents/vibesong/work/jade_r12/ref/'
S=480
s=Image.new('RGB',(S*4,S*2+720),'white')
n=['face_front','face_q34','face_side','expr_sing','expr_smile','expr_blink','expr_O']
for i,f in enumerate(n): s.paste(Image.open(f'{d}/{f}.png').resize((S,S),Image.LANCZOS),((i%4)*S,(i//4)*S))
s.paste(Image.open(R+'h2_face_chart.png').resize((S,S)),(3*S,S))
for i,f in enumerate(['body_front','body_q34','body_side','body_back']): s.paste(Image.open(f'{d}/{f}.png').resize((480,720),Image.LANCZOS),(i*480,2*S))
s.save(f'{d}/sheet.jpg',quality=88)

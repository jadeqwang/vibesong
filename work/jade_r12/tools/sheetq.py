import sys
from PIL import Image
d=sys.argv[1]; R='/home/jade/Documents/vibesong/work/jade_r12/ref/'
S=640
s=Image.new('RGB',(S*3,S*2),'white')
for i,f in enumerate(['face_front','face_q34','face_side','expr_sing']): s.paste(Image.open(f'{d}/{f}.png').resize((S,S),Image.LANCZOS),((i%3)*S,(i//3)*S))
s.paste(Image.open(R+'h2_face_chart.png').resize((S,S)),(S,S)); s.paste(Image.open(R+'h2_face_battle.png').resize((S,S)),(2*S,S))
s.save(f'{d}/sheet.jpg',quality=88)

import sys; sys.path.insert(0, __file__.rsplit('/', 1)[0])
from lib import *
c = Image.open(T + '_work/cands/C0.png')
up = place(c); up.save(T + '_work/C0_frame.png')
for d in (28, 34):
    r = place(rot_clean(c, d)); r.save(T + f'_work/C0_rot{d}_frame.png')
sheet([up, Image.open(T + '_work/C0_rot28_frame.png'), Image.open(T + '_work/C0_rot34_frame.png'), Image.open(ROOT + 'assets/sprites/eraser_chase_x2.png').crop((0, 0, 132, 124))]).save(T + '_work/C0_starts.png')

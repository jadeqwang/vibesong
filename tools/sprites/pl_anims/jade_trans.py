"""jade_trans: build pixel Jade's sing -> stand in-between strips (engine/checkpoints/jade_trans.md).
Raw PixelLab results in jade_v4/_work/trans/{b1,b2}; output jade_v4/strips/jade_sing_to_stand_<v>/east/frame_00N.png
(5 in-betweens only: the end poses are the existing jade_sing f0 / jade_drum f0). Colours snapped to the sing0+drum0 palette."""
import glob, os
from PIL import Image
R = os.path.join(os.path.dirname(__file__), '../../../assets/sprites/pixellab/jade_v4')
SRC = {'v1': sorted(glob.glob(R + '/_work/trans/b2/f*.png'))[1:6],
       'v1b': sorted(glob.glob(R + '/_work/trans/b1/z/HairDown/animations/sing_to_stand/east/frame_*.png'))[1:6]}
pal = sorted({p for f in ('jade_sing', 'jade_drum') for p in Image.open(f'{R}/strips/{f}/east/frame_000.png').convert('RGBA').getdata() if p[3]})
def snap(p):
    if p[3] < 128: return (0, 0, 0, 0)
    return min(pal, key=lambda q: (q[0]-p[0])**2*3 + (q[1]-p[1])**2*4 + (q[2]-p[2])**2*2)
for v, fs in SRC.items():
    out = f'{R}/strips/jade_sing_to_stand_{v}/east'; os.makedirs(out, exist_ok=True)
    for i, f in enumerate(fs):
        im = Image.open(f).convert('RGBA'); assert im.size == (124, 124)
        im.putdata([snap(p) for p in im.getdata()]); im.save(f'{out}/frame_{i:03d}.png')
    print(v, len(fs), 'frames ->', out)

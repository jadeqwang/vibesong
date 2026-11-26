"""view.py <frames_dir> <out_png> [scale]: contact sheet of an animation dir (frame_*.png), half-size by default grid 5 wide."""
import sys, glob; sys.path.insert(0, __file__.rsplit('/', 1)[0])
from lib import *
fs = sorted(glob.glob(sys.argv[1] + '/frame_*.png')); ims = [Image.open(f).convert('RGBA') for f in fs]
for f, i in zip(fs, ims): print(f.rsplit('/', 1)[1], i.size, i.getbbox())
s = sheet(ims, 1, cols=5); s.save(sys.argv[2])

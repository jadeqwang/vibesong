"""mp_draw.py IMG PTS.json OUT.png [scale]: draw eye/lip/brow/oval contours (QA)."""
import sys, json
sys.path.insert(0, __import__('os').path.dirname(__file__))
from mp_idx import *
from PIL import Image, ImageDraw
im = Image.open(sys.argv[1]).convert('RGB'); P = json.load(open(sys.argv[2])); W, H = im.size
s = float(sys.argv[4]) if len(sys.argv) > 4 else 1
im = im.resize((int(W * s), int(H * s))); d = ImageDraw.Draw(im); W, H = im.size
for idx, col in [(EYE_R, (255, 0, 0)), (EYE_L, (255, 0, 0)), (LIP_OUT, (0, 200, 255)), (LIP_IN, (0, 255, 0)), (BROW_R, (255, 255, 0)),
                 (BROW_L, (255, 255, 0)), (OVAL, (255, 0, 255))]:
    pts = [(P[i][0] * W, P[i][1] * H) for i in idx]
    d.line(pts + [pts[0]], fill=col, width=1)
for i in NOSE: d.ellipse([P[i][0] * W - 2, P[i][1] * H - 2, P[i][0] * W + 2, P[i][1] * H + 2], fill=(255, 128, 0))
im.save(sys.argv[3])

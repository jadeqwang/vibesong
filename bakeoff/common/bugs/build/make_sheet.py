# Compose the RIG contact sheet: lineup (front + 3/4, five bugs next to Jade at true scale) + one dance strip + feet stats.
#   .venv/bin/python bakeoff/common/bugs/build/make_sheet.py OUTDIR(out/db_rig) [STRIPDIR]
import glob, json, os, sys
from PIL import Image, ImageDraw, ImageFont
out = sys.argv[1]; strip = sys.argv[2] if len(sys.argv) > 2 else os.path.join(out, 'dance')
def font(n):
    for p in ('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', '/usr/share/fonts/TTF/DejaVuSans.ttf'):
        if os.path.exists(p): return ImageFont.truetype(p, n)
    return ImageFont.load_default()
F, Fs = font(22), font(16)
A = Image.open(os.path.join(out, 'lineup_front.png')).convert('RGB'); B = Image.open(os.path.join(out, 'lineup_34.png')).convert('RGB')
W = A.width
frames = sorted(glob.glob(os.path.join(strip, 'd_*.png')))
tiles = [Image.open(f).convert('RGB') for f in frames]
th = 0
if tiles:
    k = W / (tiles[0].width * len(tiles)); tiles = [t.resize((int(t.width * k), int(t.height * k))) for t in tiles]; th = tiles[0].height
turn = sorted(glob.glob(os.path.join(out, 'turn', 'turn_*.png')))
tt = [Image.open(f).convert('RGB') for f in turn]
if tt:
    k = W / (tt[0].width * len(tt)); tt = [t.resize((int(t.width * k), int(t.height * k))) for t in tt]
tth = tt[0].height if tt else 0
cap = 40
S = Image.new('RGB', (W, A.height + B.height + th + tth + cap * 4 + 22), (245, 242, 236)); d = ImageDraw.Draw(S)
y = 0
def label(txt):
    global y; d.text((10, y + 8), txt, fill=(20, 20, 20), font=F); y += cap
label('True scale: Jade 1.60 | ladybug 0.70 | beetle, moth, caterpillar (+4 followers), firefly 0.90 m (lines 0.7 / 0.9 / 1.6)')
S.paste(A, (0, y)); y += A.height
label('3/4 view'); S.paste(B, (0, y)); y += B.height
if tt:
    label('turntable (rest pose, ladybug)'); x = 0
    for t in tt: S.paste(t, (x, y)); x += t.width
    y += tth
note = ''
fj = os.path.join(strip, 'feet_stats.json')
if os.path.exists(fj): note = ' | ' + json.load(open(fj)).get('summary', '')
label('CMU 141_12 twist -> playthru retarget.py (unchanged) -> beetle, EEVEE')
d.text((10, y - 2), note.strip(' |'), fill=(60, 60, 60), font=Fs); y += 22
x = 0
for t in tiles: S.paste(t, (x, y)); x += t.width
S.save(os.path.join(out, 'sheet.jpg'), quality=88); print('sheet ->', os.path.join(out, 'sheet.jpg'), S.size)

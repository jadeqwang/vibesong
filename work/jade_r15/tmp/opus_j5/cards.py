"""Blind reader cards: LEFT | DRAWING | RIGHT, registered. Two readers, sides swapped between them, one identical-pair control each.
usage: cards.py NAME BASE_DIR CAND_DIR REGIONSPEC [scale]
REGIONSPEC: 'view:y0:y1:x0:x1,view:...'  ('full' = whole figure for all four views)
Writes readers/NAME/r1, r2 (card1..N.png, neutral names) and readers/NAME_key.json (outside the reader dirs)."""
import sys, os, json, random, cv2, numpy as np
A = '/home/jade/Documents/vibesong/work/jade_r15/tmp/astra_body'; O = os.getcwd()
name, base, cand, spec = sys.argv[1:5]; sc = float(sys.argv[5]) if len(sys.argv) > 5 else 1.0
base, cand = os.path.abspath(base), os.path.abspath(cand)
os.chdir(A); sys.path.insert(0, A); sys.path.insert(0, A + '/tools')
import comparison as C
os.chdir(O)
if spec == 'full': regs = [(v, 0, 1010, 16, 432) for v in C.views]
else: regs = [(p.split(':')[0], *map(int, p.split(':')[1:])) for p in spec.split(',')]
rng = random.Random(hash(name) % 1000003)
first = [rng.random() < .5 for _ in regs]  # True: candidate on the LEFT for reader 1
key = {}
for r in (1, 2):
    cases = [(reg, ['cand', 'base'] if (first[i] == (r == 1)) else ['base', 'cand']) for i, reg in enumerate(regs)]
    ctl = regs[rng.randrange(len(regs))]
    cases.append((ctl, ['base', 'base'] if r == 1 else ['cand', 'cand']))
    rng.shuffle(cases)
    d = f'readers/{name}/r{r}'; os.makedirs(d, exist_ok=True)
    for i, ((v, y0, y1, x0, x1), order) in enumerate(cases, 1):
        src = {'base': base, 'cand': cand}
        cells = [C.render(src[order[0]], v)[y0:y1, x0:x1], C.drawing(v)[0][y0:y1, x0:x1], C.render(src[order[1]], v)[y0:y1, x0:x1]]
        cells = [cv2.resize(c, None, fx=sc, fy=sc, interpolation=cv2.INTER_CUBIC if sc > 1 else cv2.INTER_AREA) for c in cells]
        w = cells[0].shape[1]; canvas = np.hstack([np.pad(c, ((30, 0), (4, 4), (0, 0)), constant_values=255) for c in cells])
        for j, h in enumerate(['LEFT', 'DRAWING (reference)', 'RIGHT']):
            cv2.putText(canvas, h, (j * (w + 8) + 8, 21), 0, .6, (30, 30, 30), 1, cv2.LINE_AA)
        cv2.imwrite(f'{d}/card{i}.png', canvas)
        key[f'r{r}/card{i}'] = dict(view=v, left=order[0], right=order[1])
json.dump(key, open(f'readers/{name}_key.json', 'w'), indent=1)
print(name, len(key), 'cards')

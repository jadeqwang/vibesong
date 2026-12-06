# r6/m/sheet.py OUT.jpg REGION TAG... : rows = views, cols = ref | each tag's zoom render (half size, labelled)
import sys, cv2, numpy as np, json
out, reg, tags = sys.argv[1], sys.argv[2], sys.argv[3:]
D = '/home/jade/Documents/vibesong/work/max_r1/metric/out/'
views = [k for k in json.load(open(f'{D}{tags[0]}/region/{reg}_scores.json'))]
rows = []
for v in views:
    ims = [cv2.imread(f'{D}{tags[0]}/region/{reg}_{v}_ref.png')]; labs = ['drawing ' + v]
    for t in tags:
        ims.append(cv2.imread(f'{D}{t}/region/{reg}_{v}.png')); s = json.load(open(f'{D}{t}/region/{reg}_scores.json')).get(v, {}); labs.append(f"{t} {s.get('lpips', 0):.3f}")
    ims = [cv2.resize(i, (512, 512), interpolation=cv2.INTER_AREA) for i in ims]
    for i, l in zip(ims, labs): cv2.putText(i, l, (8, 24), 0, .7, (0, 0, 255), 2)
    rows.append(np.hstack(ims))
cv2.imwrite(out, np.vstack(rows), [cv2.IMWRITE_JPEG_QUALITY, 88]); print(out)

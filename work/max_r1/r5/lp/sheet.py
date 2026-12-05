# r5/lp/sheet.py OUT REGION TAG... : rows = shots, cols = ref | TAG... (region zoom pngs), + region lpips printed
import sys, json, cv2, numpy as np
W = '/home/jade/Documents/vibesong/work/max_r1'; out, reg, tags = sys.argv[1], sys.argv[2], sys.argv[3:]
sh = list(json.load(open(f'{W}/metric/out/{tags[0]}/region/{reg}_scores.json')).keys()); rows = []
for s in sh:
    ims = [cv2.imread(f'{W}/metric/out/{tags[0]}/region/{reg}_{s}_ref.png')]
    for t in tags:
        im = cv2.imread(f'{W}/metric/out/{t}/region/{reg}_{s}.png'); sc = json.load(open(f'{W}/metric/out/{t}/region/{reg}_scores.json'))[s]['lpips']
        cv2.putText(im, f'{t} {sc:.3f}', (8, 28), 0, .9, (0, 0, 0), 2); ims.append(im)
    rows.append(np.hstack([cv2.resize(i, (384, 384)) for i in ims]))
cv2.imwrite(out, np.vstack(rows), [cv2.IMWRITE_JPEG_QUALITY, 92])
for t in tags: print(t, reg, ' '.join(f"{v['lpips']:.3f}" for v in json.load(open(f'{W}/metric/out/{t}/region/{reg}_scores.json')).values()))

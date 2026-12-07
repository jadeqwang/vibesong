# maxdiff audit: compare two render folders file by file (same shot list). Reports max abs diff, #pixels differing, and the
# bounding rows of differences; HEAD rows = pixels above the collar line given per shot set (default whole image).
import sys, os, json, numpy as np, cv2
A, B = sys.argv[1], sys.argv[2]; out = {}
for f in sorted(os.listdir(A)):
    if not f.endswith('.png'): continue
    a = cv2.imread(f'{A}/{f}', cv2.IMREAD_UNCHANGED).astype(int); b = cv2.imread(f'{B}/{f}', cv2.IMREAD_UNCHANGED)
    if b is None: out[f] = 'MISSING'; continue
    d = np.abs(a - b.astype(int)).max(2) if a.ndim == 3 else np.abs(a - b)
    ys = np.flatnonzero(d.any(1))
    out[f] = dict(maxdiff=int(d.max()), npx=int((d > 0).sum()), rows=[int(ys.min()), int(ys.max())] if len(ys) else None, h=int(d.shape[0]))
json.dump(out, open(sys.argv[3], 'w'), indent=0) if len(sys.argv) > 3 else None
for k, v in out.items(): print(k, v)
print('ALL_IDENTICAL' if all(isinstance(v, dict) and v['maxdiff'] == 0 for v in out.values()) else 'DIFFS')

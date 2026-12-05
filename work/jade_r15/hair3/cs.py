# cs.py TAG [w] : compact contact sheet of the 9 zoom renders (+ front/profile/q34 heads) -> out/TAG_cs.jpg ; REF=1 gives the reference crops instead
import sys, cv2, glob, os, numpy as np
T = sys.argv[1]; w = int(sys.argv[2]) if len(sys.argv) > 2 else 380; k = 'ref' if os.environ.get('REF') else 'ren'
fs = sorted(glob.glob(f'out/{T}_z_*_{k}.png')); ims = [cv2.resize(cv2.imread(f), (w, w), interpolation=cv2.INTER_AREA) for f in fs]
if not os.environ.get('REF') and not os.environ.get('NOHEAD'):
    for v in ('head_front', 'head_q34_l', 'head_profile_l'):
        ims.append(cv2.resize(cv2.imread(f'out/{T}_r/{v}.png')[60:760, 160:860], (w, w), interpolation=cv2.INTER_AREA))
while len(ims) % 4: ims.append(np.zeros_like(ims[0]))
cv2.imwrite(f'out/{T}_cs{"ref" if k=="ref" else ""}.jpg', np.vstack([np.hstack(ims[i:i + 4]) for i in range(0, len(ims), 4)]), [cv2.IMWRITE_JPEG_QUALITY, 88]); print([os.path.basename(f)[len(T) + 3:-8] for f in fs])

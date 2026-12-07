# collab_ear/uvcode.py SRC : glb/code_{bcc,bcf,bcw}_SRC.glb = SRC with Body image 0 = UV codes / grey (decode: uvdec.py). (after r10/b/mkcode.py)
import sys; sys.path.insert(0, '/home/jade/Documents/vibesong/work/max_r1/r9/m'); from glbio import *
W = '/home/jade/Documents/vibesong/work/max_r1'; src = sys.argv[1]; H = Wd = 4096
x = np.arange(Wd)[None, :].repeat(H, 0); y = np.arange(H)[:, None].repeat(Wd, 1)
C = np.dstack([(y % 64) * 2.5 + 1, (x % 64) * 2.5 + 1, 0 * x + 80]).round().astype(np.uint8)
C2 = np.dstack([y * 160 / (H - 1), x * 160 / (Wd - 1), 0 * x + 80]).round().astype(np.uint8)
for nm, im in (('bcf', C), ('bcc', C2), ('bcw', np.full_like(C, 160))):
    j, v = read_glb(f'{W}/build/{src}.glb'); setimg(j, v, 0, im); write_glb(f'glb/code_{nm}_{src}.glb', j, v)

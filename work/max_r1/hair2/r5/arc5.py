# r5/arc5.py TAG [TAG..] : profile (+ q34/back/high_front) silhouette radius along the crown-to-nape ARC around the projected head centre C, drawing vs render (CPU, cpu4 rasteriser).
# angle 0 = toward the face (horizontal), 90 = straight up, 180 = straight back, 210-240 = nape. Prints render-minus-drawing in mm per 10 deg (both profiles),
# plus mass: hair-matte area per sector (front-top 20-70, top 70-110, back-top 110-160, back 160-215) render/drawing ratio, and silhouette curvature (2nd difference of r) sum.
import sys; sys.path.insert(0, '/home/jade/Documents/vibesong/work/max_r1/hair2/r4'); sys.argv_ = sys.argv; sys.argv = ['x']
exec(open('/home/jade/Documents/vibesong/work/max_r1/hair2/r4/cpu4.py').read().split('VW = {')[0])
sys.argv = sys.argv_
C3 = np.array([0.0, -0.015, 1.50]); ANG = np.arange(0, 241, 10)
def polar(m, v, ang):
    c = cam(v); p = proj(c, C3[None])[0]; mm = SH[v]['ortho'] * 1000 / 1024
    face_left = 'profile_l' in v   # profile_l: face points to image-left
    out = []
    for a in ang:
        t = np.radians(a); dx = (-np.cos(t) if face_left else np.cos(t)); dy = -np.sin(t)
        rr = np.arange(0, 400, 0.5); x = np.round(p[0] + dx * rr).astype(int); y = np.round(p[1] + dy * rr).astype(int)
        ok = (x >= 0) & (x < 1024) & (y >= 0) & (y < 1024); x, y = x[ok], y[ok]; r = rr[ok]; inside = m[y, x]
        out.append(r[inside].max() * mm if inside.any() else 0)
    return np.array(out), p
def sector_area(h, v, p):
    face_left = 'profile_l' in v; H, Wd = h.shape; yy, xx = np.mgrid[0:H, 0:Wd]
    dx = (p[0] - xx) if face_left else (xx - p[0]); a = np.degrees(np.arctan2(p[1] - yy, dx)) % 360
    return {s: int((h & (a >= lo) & (a < hi)).sum()) for s, (lo, hi) in dict(ft=(20, 70), top=(70, 110), bt=(110, 160), bk=(160, 215)).items()}
VV = ['head_profile_l', 'head_profile_r']
for T in sys.argv[1:]:
    print('==', T, ' render - drawing, mm, along the arc (deg: 0 face, 90 up, 180 back)')
    print('      ' + ' '.join(f'{a:4d}' for a in ANG))
    for v in VV:
        a, As, Ah, Af = ref(v); im = idmap(T, v); Bs = im > 0; Bh = im == 3
        rd, p = polar(As, v, ANG); rr_, _ = polar(Bs, v, ANG)
        print(f'{v[13:]:5s} ' + ' '.join(f'{x:+4.0f}' for x in rr_ - rd) + f'   curv(sum|d2r|) drw {np.abs(np.diff(rd[4:22],2)).sum():.0f} ren {np.abs(np.diff(rr_[4:22],2)).sum():.0f}')
        sa, sb = sector_area(Ah, v, p), sector_area(Bh, v, p)
        print('      hair area ren/drw: ' + ' '.join(f'{k} {sb[k] / max(sa[k], 1):.2f}' for k in sa) + '   drw r(mm) ' + ' '.join(f'{x:.0f}' for x in rd[::3]))

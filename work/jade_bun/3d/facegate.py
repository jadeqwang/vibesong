"""Face gate for the updo: face core = Jade's Body inner face (|x| < 6 cm, z > 4 cm, 1.385 < y < 1.525 m: eyes, brows, nose, mouth) + Eyes + Lash,
visible with no hair, eroded 6 px. Counts per view: core px, core px changed vs the hair-down baseline render (oj_core_j1c, same
session/look/cameras), and core px the new hair or pencils cover (render differs AND the hair-down build did not differ there from bare).
usage: facegate.py NEW_DIR BASE_DIR BARE_DIR -> json  (BARE = hair-down build rendered with hair hidden)"""
import sys, json; sys.path.insert(0, '.'); from lib3d import *
nd, bd, rd = sys.argv[1], sys.argv[2], sys.argv[3]
g = GLB(CORE); BV, BF = load_mesh(g, 'Body'); EV, EF = load_mesh(g, 'Eyes'); LV, LF = load_mesh(g, 'Lash')
C3 = BV[BF].mean(1); fz = (np.abs(C3[:, 0]) < 0.060) & (C3[:, 2] > 0.040) & (C3[:, 1] > 1.385) & (C3[:, 1] < 1.525)   # eyes, brows, nose, mouth
keep = BV[BF][:, :, 1].min(1) > 1.2
res = {}
for v in VIEWS:
    lab = raster([(BV, BF[keep & ~fz], 1), (BV, BF[fz], 2), (EV, EF, 2), (LV, LF, 2)], v)
    core = cv2.erode((lab == 2).astype(np.uint8), np.ones((13, 13), np.uint8)) > 0
    a = cv2.imread(f'{nd}/{v}.png').astype(int); b = cv2.imread(f'{bd}/{v}.png').astype(int)
    r = cv2.imread(f'{rd}/{v}.png').astype(int)
    ch = (np.abs(a - b).max(2) > 2) & core
    cov_new = (np.abs(a - r).max(2) > 2) & core; cov_old = (np.abs(b - r).max(2) > 2) & core
    face_changed = ch & ~cov_new & ~cov_old          # a face pixel that no hair covers in either build, yet differs
    res[v] = dict(core_px=int(core.sum()), changed_vs_hairdown_px=int(ch.sum()), new_hair_covers_px=int(cov_new.sum()), old_hair_covered_px=int(cov_old.sum()),
                  uncovered_face_px_changed=int(face_changed.sum()))
    ch = cov_new
    if ch.any():
        dbg = cv2.imread(f'{nd}/{v}.png'); dbg[core] = (dbg[core] * 0.6 + [0, 80, 0]).astype(np.uint8); dbg[ch] = (0, 0, 255); cv2.imwrite(f'out/facegate_{v}.jpg', cv2.resize(dbg, (512, 640)))
print(json.dumps(res, indent=0)); json.dump(res, open(f'{nd}/facegate.json', 'w'), indent=1)

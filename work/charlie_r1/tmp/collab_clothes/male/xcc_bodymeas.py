"""Charlie body vs the turnaround at the solved body cameras (CPU, xcc). Bare-body silhouettes (Body + CharlieBody, every
primitive; head hair/cap separately) posed with each panel's shot pose (pose dicts must be written for THIS glb's rest: use
xcc_posefix.py), and per view:
  shoulder-top offset (cm, + = model shoulder line BELOW the drawn tee's): front/q34/back in columns 9-14 cm either side of the
  head centre; profile over the arm (shoulder joint column +-1.5 cm). Search starts below the projected chin.
  front: chin -> shoulder line (cm) model vs drawing; back: nape (lowest hair row at the centre) -> shoulder line.
  front: bideltoid width (hh = 0.238 m) = run through the centre on the row 5 cm below the shoulder line (model body vs drawn tee incl. sleeves), neck width.
usage: xcc_bodymeas.py GLB SHOTS4.json OUT.npz [label]     (SHOTS4 = the 4 panel shots of xcc_cam2.json, posefixed for GLB)"""
import sys, json, numpy as np, cv2
sys.path.insert(0, '/home/jade/Documents/vibesong/work/charlie_r1/tmp/collab_clothes')
import glbpose as gp, camlib as cl
GLBP, SHOTS, OUT = sys.argv[1:4]; LABEL = sys.argv[4] if len(sys.argv) > 4 else GLBP.split('/')[-1]
HH = 0.238; CHIN = np.array([0.0, 1.367, 0.09])
cams = json.load(open('/home/jade/Documents/vibesong/work/charlie_r1/tmp/collab_clothes/xcc_cam2.json'))
shots = {s['name']: s for s in json.load(open(SHOTS))}
seg = np.load('/home/jade/Documents/vibesong/work/charlie_r1/tmp/collab_clothes/seg_body_turn.npz'); C = seg['cls']
HAIRM = {'cap', 'fringe', 'CharlieRightCurlEnds', 'CharlieCap', 'CharlieCurls'}
D = gp.load(GLBP)
names = [n for n in D['meshes'] if n in ('Body', 'CharlieBody') or n in HAIRM]
VIEW = {0: 'front', 1: 'q34', 2: 'side', 3: 'back'}
res = {}; masks = {}
for r in cams:
    v = VIEW[r['panel']]; sh = shots[r['shot']['name']]; pose = sh.get('pose', {})
    cam = (r['yaw'], r['pitch'], r['roll'], r['px_per_m'], r['cx'], r['cy']); s = r['px_per_m']
    body = np.zeros(C.shape, bool); hair = np.zeros(C.shape, bool)
    for (n, m, V, F) in gp.posed(D, pose, names=names):
        uv = cl.project(V, *cam); mk = cl.raster(uv, F, C.shape)
        if n in HAIRM: hair |= mk
        else: body |= mk
    J = gp.joint_pos(D, pose); prj = lambda p: cl.project(np.array([p]), *cam)[0]
    hc = prj(J['Head']); chin = prj(CHIN)
    x0, x1 = r['crop']; fig = (C > 0) & (C != 5) & (C != 6); figall = C > 0
    fig[:, :x0] = fig[:, x1:] = False; body[:, :x0] = body[:, x1:] = False
    masks[v] = body.astype(np.uint8) + 2*(hair & ~body)
    y0 = int(chin[1]) + 2; o = {}
    def first(mask, x):
        a = np.flatnonzero(mask[y0:, x]); return (a[0]+y0) if len(a) else None
    if v == 'side':
        cols = []
        for arm in ('LeftArm', 'RightArm'):
            cols.append(prj(J[arm])[0])
        cx = min(cols, key=lambda c: abs(c-hc[0]))   # near-side shoulder column
        dm, dd = [], []
        for x in range(int(cx-0.015*s), int(cx+0.015*s)+1):
            a, b = first(body & ~hair, x), first(fig, x)
            if a is not None and b is not None: dm.append(a); dd.append(b)
        o['arm'] = round(float(np.median(np.array(dm)-np.array(dd))/s*100), 1) if dm else None
        # torso depth at chest/waist rows (chin + 12..30 cm): profile faces -x (nose left). front = + when the body front is BEHIND
        # the drawn tee front; back = + when the body back sticks out BEYOND the drawn back (cm)
        fr, bk = [], []
        for yy in range(int(chin[1]+0.12*s), int(chin[1]+0.30*s)):
            a = np.flatnonzero(body[yy, x0:x1] & ~hair[yy, x0:x1]); b = np.flatnonzero(fig[yy, x0:x1])
            if len(a) and len(b): fr.append(a[0]-b[0]); bk.append(a[-1]-b[-1])
        o['depth_front_cm'] = round(float(np.median(fr)/s*100), 1) if fr else None
        o['depth_back_cm'] = round(float(np.median(bk)/s*100), 1) if bk else None
    else:
        for side in (-1, 1):
            dm, dd = [], []
            for d in np.arange(0.09, 0.141, 0.01):
                x = int(hc[0]+side*d*s); a, b = first(body & ~hair, x), first(fig, x)
                if a is not None and b is not None: dm.append(a); dd.append(b)
            o['L' if side < 0 else 'R'] = round(float(np.median(np.array(dm)-np.array(dd))/s*100), 1) if dm else None
    if v in ('front', 'back'):   # trapezius slope (deg) between 7.5 and 12.5 cm from the head centre, both sides, model vs drawing
        tm, td = [], []
        for sd in (-1, 1):
            a0, a1 = first(body & ~hair, int(hc[0]+sd*0.075*s)), first(body & ~hair, int(hc[0]+sd*0.125*s))
            b0, b1 = first(fig, int(hc[0]+sd*0.075*s)), first(fig, int(hc[0]+sd*0.125*s))
            if None not in (a0, a1): tm.append(np.degrees(np.arctan2(a1-a0, 0.05*s)))
            if None not in (b0, b1): td.append(np.degrees(np.arctan2(b1-b0, 0.05*s)))
        o['trap_deg'] = dict(model=round(float(np.mean(tm)), 1) if tm else None, drawing=round(float(np.mean(td)), 1) if td else None)
        shm = np.median([first(body & ~hair, int(hc[0]+sd*d*s)) or 0 for sd in (-1, 1) for d in (0.10, 0.12)])
        shd = np.median([first(fig, int(hc[0]+sd*d*s)) or 0 for sd in (-1, 1) for d in (0.10, 0.12)])
        if v == 'front':
            o['chin_to_shoulder_cm'] = dict(model=round(float((shm-chin[1])/s*100), 1), drawing=round(float((shd-chin[1])/s*100), 1))
            def run(mask, yy, xc):   # contiguous run through the centre column on row yy
                row = mask[yy]; l = r_ = int(xc)
                if not row[l]: return 0
                while l > x0 and row[l-1]: l -= 1
                while r_ < x1-1 and row[r_+1]: r_ += 1
                return r_-l
            wm = run(body, int(shm+0.05*s), hc[0]); wd = run(C == 2, int(shd+0.05*s), hc[0])
            o['bideltoid_hh'] = dict(model=round(float(wm/s/HH), 2), drawing_tee=round(float(wd/s/HH), 2))
            ny = int(chin[1]+0.4*(shm-chin[1])); row = np.flatnonzero(body[ny, x0:x1] & ~hair[ny, x0:x1])
            o['neck_width_cm'] = round(float(np.ptp(row)/s*100), 1) if len(row) else None
        else:
            c0 = int(hc[0]); hcol = np.flatnonzero((C[:, c0] == 6)); nape_d = hcol.max() if len(hcol) else None
            hm = np.flatnonzero(hair[:, c0]); nape_m = hm.max() if len(hm) else None
            o['nape_to_shoulder_cm'] = dict(model=round(float((shm-nape_m)/s*100), 1) if nape_m is not None else None,
                                            drawing=round(float((shd-nape_d)/s*100), 1) if nape_d is not None else None)
    # legs: % of bare-body pixels between y 0.70 (below the hands) and the ankles (y 0.12) that fall OUTSIDE the drawn jeans/figure
    yh = int(prj([0, 0.70, 0])[1]); ya = int(prj([0, 0.12, 0])[1])
    lb = body[yh:ya] & ~hair[yh:ya]; o['legs_out_pct'] = round(float((lb & ~figall[yh:ya]).sum()/max(lb.sum(), 1)*100), 1)
    res[v] = o
np.savez(OUT, **masks)
json.dump(dict(label=LABEL, views=res), open(OUT.replace('.npz', '.json'), 'w'), indent=1)
print('BODYMEAS', LABEL, json.dumps(res))

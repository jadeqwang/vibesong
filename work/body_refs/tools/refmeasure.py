# Measure reference rigs (ref/*.npz from bl_export.py) and our glbs with one set of rules; glTF axes (x, y up, z forward).
import sys, json, numpy as np
sys.path.insert(0, __file__.rsplit('/',1)[0]); from glbload import GLB
SKIP = ('eye','teeth','tongue','gums','brow','lash','cornea','dot','zipper')
def load_ref(name):
    d = np.load(f'ref/{name}.npz'); C = dict(skin=[], clothes=[], hair=[], head=None, tris=[])
    for k in d:
        if not k.startswith('V_'): continue
        n = k[2:].lower(); V = d[k]; T = d['T_'+k[2:]]
        if any(s in n for s in SKIP): continue
        grp = 'hair' if ('hair' in n) else 'skin' if (n.endswith('_body') or n.endswith('_head')) else 'clothes'
        C[grp].append(V); C['tris'].append((grp, V, T))
        if n.endswith('_head'): C['head'] = V
    B = {k[2:]: d[k] for k in d if k.startswith('B_')}
    pick = lambda *c: next(B[x][0] for x in c if x in B)
    C['J'] = dict(arm_L=pick('DEF_UpperArm_1_L','DEF_Upperarm1_L','DEF_UpperArm1_L'), arm_R=pick('DEF_UpperArm_1_R','DEF_Upperarm1_R','DEF_UpperArm1_R'),
                  fore_L=pick('DEF_Forearm_1_L','DEF_Forearm1_L'), sc_L=pick('DEF_Shoulder_L','DEF_Clavicle_L'), neck=pick('DEF_Neck'), head=pick('DEF_Head'))
    return C
def load_glb(path, bodies):
    g = GLB(path); skin = g.J['skins'][0]; names = [g.J['nodes'][j]['name'] for j in skin['joints']]
    ibm = g.get(skin['inverseBindMatrices']).reshape(-1,4,4).astype(float); J = {n: np.linalg.inv(m.T)[:3,3] for n, m in zip(names, ibm)}
    C = dict(skin=[], clothes=[], hair=[], tris=[]); H = []
    for mn in bodies + ['JadeHair', 'fringe', 'cap']:
        ms = [m for m in g.J['meshes'] if m['name'] == mn]
        if not ms: continue
        for pr in ms[0]['primitives']:
            V = g.get(pr['attributes']['POSITION']).astype(float); T = g.get(pr['indices']).reshape(-1,3)
            grp = 'hair' if mn in ('JadeHair','fringe','cap') else 'skin'
            C[grp].append(V); C['tris'].append((grp, V, T))
            if grp == 'skin' and 'JOINTS_0' in pr['attributes']:
                Jt = g.get(pr['attributes']['JOINTS_0']); Wt = g.get(pr['attributes']['WEIGHTS_0']).astype(float)
                hw = (Wt * (Jt == names.index('Head'))).sum(1); H.append(V[hw > 0.99])
    C['head'] = np.vstack(H)
    C['J'] = dict(arm_L=J['LeftArm'], arm_R=J['RightArm'], fore_L=J['LeftForeArm'], sc_L=J['LeftShoulder'], neck=J['Neck'], head=J['Head'])
    return C
def tri_arr(C, grps):
    return np.vstack([V[T] for g, V, T in C['tris'] if g in grps])
def cut(TR, axis, v):
    # intersection points of triangle edges with the plane coord[axis] = v
    out = []
    for a, b in ((0,1),(1,2),(2,0)):
        A = TR[:,a]; B = TR[:,b]; da = A[:,axis]-v; db = B[:,axis]-v; m = (da*db) < 0
        t = da[m]/(da[m]-db[m]); out.append(A[m] + t[:,None]*(B[m]-A[m]))
    return np.vstack(out)
def measure(C):
    TS = tri_arr(C, ('skin',)); TU = tri_arr(C, ('skin','clothes'))
    U = np.vstack(C['skin'] + C['clothes']); Hd = C['head']; J = C['J']
    top = Hd[:,1].max()
    # chin: midline cut of the skin; nose = most forward point in the top 45 % of the cut below the crown;
    # chin = extreme of the cut below the nose along the forward-down 35 deg direction
    M = cut(TS, 0, 0.0); M = M[(M[:,1] < top) & (M[:,1] > top - 0.6)]
    hm = M[M[:,1] > top - 0.6*(top - M[:,1].min())] if False else M
    up = M[M[:,1] > top - 0.75*(top - Hd[:,1].min())]
    nose = up[np.argmax(up[:,2])]
    lo = M[(M[:,1] < nose[1] - 0.01) & (M[:,2] > nose[2] - 0.12) & (M[:,1] > J['neck'][1] + 0.3*(J['head'][1] - J['neck'][1]))]
    sc_ = lo[:,2]*np.cos(np.radians(35)) - lo[:,1]*np.sin(np.radians(35))
    chin = lo[np.argmax(sc_), 1]
    hh = top - chin
    cr = Hd[(Hd[:,1] > chin + 0.6*hh) & (Hd[:,1] < top - 0.03)]
    head_w = max(2*np.abs(cr[np.abs(cr[:,1]-y) < 0.003, 0]).max() for y in np.arange(chin+0.6*hh, top-0.03, 0.004) if (np.abs(cr[:,1]-y) < 0.003).any())
    jx = (J['arm_L'][0] - J['arm_R'][0]); jy = J['arm_L'][1]
    # upper-arm thickness perpendicular to the arm axis, in the frontal plane, 35 % down the upper arm (deltoid belly)
    ax = J['fore_L'] - J['arm_L']; L = np.linalg.norm(ax); ax /= L
    perp = np.array([-ax[1], ax[0], 0.0]); perp /= np.linalg.norm(perp)
    TA = TU - J['arm_L']; tt = TA @ ax; d0 = tt - 0.35*L
    pts = []
    for a, b in ((0,1),(1,2),(2,0)):
        m = d0[:,a]*d0[:,b] < 0; t_ = d0[m,a]/(d0[m,a]-d0[m,b]); pts.append(TA[m,a] + t_[:,None]*(TA[m,b]-TA[m,a]))
    P = np.vstack(pts); P = P[np.linalg.norm(P - np.outer(P @ ax, ax), axis=1) < 0.09]
    q = P @ perp; arm_th = q.max() - q.min()
    # neck: min skin width between chin-1cm and the SC joint (clavicle head) height
    rows = np.arange(chin - 0.01, J['sc_L'][1] + 0.25*(chin - J['sc_L'][1]), -0.002); wid = []
    for y in rows:
        q = cut(TS, 1, y); q = q[np.abs(q[:,0]) < 0.12]
        wid.append(np.ptp(q[:,0]) if len(q) > 3 else np.nan)
    wid = np.array(wid); i = np.nanargmin(wid); neck_w = wid[i]; neck_y = rows[i]
    # trapezius: top contour (union) at the neck side (x = .65 neck_w) and above the shoulder joint, front view
    def topy(x):
        q = cut(TU, 0, x); q = q[q[:,1] < chin - 0.005]; return q[:,1].max()
    xn = 0.65*neck_w; xs = J['arm_L'][0]
    trap = np.degrees(np.arctan2(topy(xn) - topy(xs), xs - xn))
    floor = U[:,1].min()
    # profile: centres (z) of the union cross-section with |x| < .6 joint half-spacing
    def zc(y, xm):
        q = cut(TU, 1, y); q = q[np.abs(q[:,0]) < xm]; return (q[:,2].min() + q[:,2].max())/2, np.ptp(q[:,2])
    sc_y = J['sc_L'][1]
    nz_mid, _ = zc(neck_y, 0.5*neck_w); nz_base, _ = zc(sc_y + 0.01, 0.6*neck_w)
    cz, cdep = zc(jy - 0.35*hh, 0.6*jx/2)
    lean = np.degrees(np.arctan2(nz_mid - nz_base, neck_y - (sc_y + 0.01)))
    seam = None
    if 'head_mesh_min' in C: seam = C['head_mesh_min']
    r = dict(head_h=hh, head_w=head_w, chin=chin, crown=top, floor=floor,
             height_heads=(top - floor)/hh, joint_spacing_hh=jx/hh, arm_thick_hh=arm_th/hh, bideltoid_est_hh=(jx + arm_th)/hh,
             neck_w_over_head_w=neck_w/head_w, neck_w_m=neck_w, bideltoid_over_stature=(jx + arm_th)/(top - floor), bideltoid_m=jx + arm_th, neck_w_hh=neck_w/hh, chin_to_sc_hh=(chin - sc_y)/hh, trap_deg=trap,
             neckbase_fwd_of_chest_mm=1000*(nz_base - cz), neckmid_fwd_of_chest_mm=1000*(nz_mid - cz), neck_lean_deg=lean,
             shjoint_fwd_of_chest_mm=1000*(J['arm_L'][2] - cz), chest_depth_hh=cdep/hh, arm_angle_deg=np.degrees(np.arcsin(-ax[1])))
    return r
if __name__ == '__main__':
    out = {}; seam_y = {}
    for name in ('snow', 'rain', 'jay'):
        C = load_ref(name); r = measure(C); r['head_mesh_min_y'] = C['head'][:,1].min(); r['head_mesh_min_below_chin_hh'] = (r['chin'] - C['head'][:,1].min())/r['head_h']; out[name] = r
    for k_, p_ in (('max_xmc55', ('../max_r1/tmp/collab_clothes/build/xmc55.glb','Body')), ('charlie_xcc_b12', ('../charlie_r1/tmp/collab_clothes/build/xcc_b12.glb','Body'))):
        g_ = GLB(p_[0]); mm = [m for m in g_.J['meshes'] if m['name'] == 'Body'][0]
        seam_y[k_] = min(float(g_.get(pr['attributes']['POSITION'])[:,1].min()) for pr in mm['primitives'])
    out['max_xmc55'] = measure(load_glb('../max_r1/tmp/collab_clothes/build/xmc55.glb', ['Body', 'MaxBody']))
    out['charlie_xcc_b12'] = measure(load_glb('../charlie_r1/tmp/collab_clothes/build/xcc_b12.glb', ['Body', 'CharlieBody']))
    for k_ in seam_y: out[k_]['head_mesh_min_y'] = seam_y[k_]; out[k_]['head_mesh_min_below_chin_hh'] = (out[k_]['chin'] - seam_y[k_])/out[k_]['head_h']
    json.dump({k: {a: float(b) for a, b in v.items()} for k, v in out.items()}, open('ref_measure.json', 'w'), indent=1)
    keys = list(out['snow'].keys())
    print('%-28s' % 'metric' + ''.join('%14s' % k[:13] for k in out))
    for k in keys:
        print('%-28s' % k + ''.join('%14.3f' % out[c].get(k, np.nan) for c in out))

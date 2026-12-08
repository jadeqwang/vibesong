# Guitar asset in its own local frame (metres): u = along the neck toward the headstock, b = bass side, f = face normal (pickguard side).
# Source: krio302 "electric Guitar Strat Type" (CC-BY-4.0), parsed by xmg_load (never executed). Scaled to 990 mm overall.
# Exposes: parts() -> list of dict(name, group, V, N, F, UV) local metres; FEAT dict (frets, strings, buttons, board);
#          textures() -> writes tex/xmg_*.png (Poly Haven CC0, tinted), returns paths.
import numpy as np, os, sys, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import xmg_load
HERE = os.path.dirname(os.path.abspath(__file__))
SRC_LEN = 33.79 - (-33.27)          # tail strap button tip .. headstock end (source units), stray mesh 11 dropped
S = 0.990 / SRC_LEN                 # m per source unit (~14.8 mm; nut width 2.83 u = 41.8 mm, a real Strat is 42 mm)
O = np.array([17.7, 6.66, 2.06])    # local origin: body centre on the back plane
def to_local(P): P = np.asarray(P, float) - O; return S * np.stack([-P[..., 0], P[..., 2], P[..., 1]], -1)
GROUP = {'guitar_body': 'GuitarBody', 'body_guard': 'GuitarGuard', 'pick_up': 'GuitarGuard', 'pick_up_frat': 'GuitarMetal', 'stainless': 'GuitarMetal',
         'wood': 'GuitarNeck', 'flat_board_rosewood': 'GuitarBoard', 'hole': 'GuitarBlack', 'stainless.001': 'GuitarMetal'}
# frets measured on the model (fret metal clusters over the board, source x), nut = cream bar at x -20.3
FRET_X = [-20.3, -18.0, -15.6, -13.4, -11.3, -9.35, -7.45, -5.8, -4.2, -2.6, -1.15, 0.15, 1.55]
STR_NUT = np.array([[-20.3, 9.883, z] for z in (3.156, 2.664, 2.166, 1.745, 1.199, 0.735)])      # low E .. high E (bass side = +z)
STR_15 = np.array([[15.0, 9.883, z] for z in (3.60, 2.875, 2.318, 1.714, 1.150, 0.602)])
FEAT = dict(
    fret_u=[float(to_local([x, 0, O[2]])[0]) for x in FRET_X],
    str_nut=to_local(STR_NUT), str_15=to_local(STR_15),
    board_f=float(to_local([0, 9.62, 0])[2]), string_f=float(to_local([0, 9.883, 0])[2]),
    btn_horn=to_local([2.0, 7.85, 9.65]), btn_tail=to_local([33.79, 7.85, 1.92]),
    neck_axis_b=float(to_local([0, 0, 2.06])[1]),
)
def string_point(i, u):
    a, b = FEAT['str_nut'][i], FEAT['str_15'][i]; t = (u - a[0]) / (b[0] - a[0]); return a + (b - a) * t
def fret_spot(i, n, back=0.35):
    """point on string i just behind fret n (fraction `back` of the gap toward fret n-1), at string height"""
    fu = FEAT['fret_u']; u = fu[n] + back * (fu[n - 1] - fu[n]); return string_point(i, u)
def box_uv(V, F, N, scale):
    """per-face dominant-axis planar UVs in metres / scale; grain runs along u (texture x). Splits verts per face group."""
    fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); ax = np.argmax(np.abs(fn), 1)
    Vo, No, UVo, Fo = [], [], [], []
    for a in range(3):
        fs = np.flatnonzero(ax == a)
        if not len(fs): continue
        vi, inv = np.unique(F[fs].ravel(), return_inverse=True); base = sum(len(v) for v in Vo)
        P = V[vi]
        uv = {0: np.c_[P[:, 1], P[:, 2]], 1: np.c_[P[:, 0], P[:, 2]], 2: np.c_[P[:, 0], P[:, 1]]}[a]   # u-axis faces use (b,f); others keep u on x
        if a == 0: uv = np.c_[P[:, 2] * 3 + P[:, 1], P[:, 1]]
        Vo.append(P); No.append(N[vi]); UVo.append(uv / scale); Fo.append(inv.reshape(-1, 3) + base)
    return np.concatenate(Vo), np.concatenate(No), np.concatenate(UVo), np.concatenate(Fo)
GAUGE_MM = (1.17, 0.91, 0.66, 0.43, 0.33, 0.25)     # 10-46 set (wound E A D, plain G B E): source strings are 2.5 mm rods
def thin_strings(V, F):
    """shrink each string cylinder radially about its own axis to a real gauge"""
    du = np.abs(V[F] [:, :, 0] - np.roll(V[F][:, :, 0], 1, axis=1)).max(1); long = du > 0.1
    vi = np.unique(F[long]); X = V[vi]; V = V.copy()
    nut_b = FEAT['str_nut'][:, 1]; s15_b = FEAT['str_15'][:, 1]; nu, su = FEAT['str_nut'][0, 0], FEAT['str_15'][0, 0]
    for k, v in zip(vi, X):
        t = (v[0] - nu) / (su - nu); bs = nut_b + (s15_b - nut_b) * t; i = int(np.argmin(np.abs(bs - v[1])))
        c = np.array([v[0], bs[i], FEAT['string_f']]); off = v - c; off[0] = 0
        V[k] = c + off * (GAUGE_MM[i] / 2.5) + np.array([v[0] - c[0], 0, 0]) * 0
        V[k, 0] = v[0]
    return V
TEXSCALE = {'GuitarBody': 1.0, 'GuitarNeck': 1.0, 'GuitarBoard': 1.0}
def parts():
    out = {}
    for p in xmg_load.load():
        if p['mesh'] == 11: continue                       # stray duplicate hardware far from the guitar
        g = GROUP[p['material']]; V = to_local(p['V']); N = np.stack([-p['N'][:, 0], p['N'][:, 2], p['N'][:, 1]], 1)
        o = out.setdefault(g, dict(V=[], N=[], F=[], n=0))
        o['V'].append(V); o['N'].append(N); o['F'].append(p['F'] + o['n']); o['n'] += len(V)
    res = []
    for g, o in out.items():
        V, N, F = np.concatenate(o['V']), np.concatenate(o['N']), np.concatenate(o['F'])
        if g == 'GuitarMetal':
            V = thin_strings(V, F)
            if int(os.environ.get('XMG_METAL_TRIS', '0')):   # xmg3: game-budget hardware (strings untouched)
                import xmg_metal_dec; V, N, F = xmg_metal_dec.metal_decimated(V, F, int(os.environ['XMG_METAL_TRIS']))
        if g in TEXSCALE: V, N, UV, F = box_uv(V, F, N, TEXSCALE[g])
        else: UV = None
        res.append(dict(name=g, V=V, N=N, F=F, UV=UV))
    return res
def _tint(im, target, keep=0.55):
    """recolour a texture to a target mean colour (BGR 0-255), keeping `keep` of its luminance contrast"""
    f = im.astype(np.float32); L = f.mean(2, keepdims=True); L = (L - L.mean()) / (L.std() + 1e-6)
    out = np.array(target, np.float32)[None, None] * (1 + keep * 0.18 * L); return np.clip(out, 0, 255).astype(np.uint8)
def textures():
    T = os.path.join(HERE, 'tex'); os.makedirs(T, exist_ok=True); D = os.path.join(HERE, 'dl_tex'); paths = {}
    ash = cv2.imread(f'{D}/ash_veneer/ash_veneer_diff_2k.jpg'); ash = cv2.resize(ash, (int(os.environ.get('XMG_TEX', 1024)),) * 2, interpolation=cv2.INTER_AREA)
    paths['GuitarBody'] = f'{T}/xmg_body_ash.png'; cv2.imwrite(paths['GuitarBody'], _tint(ash, (76, 129, 179), keep=0.6))      # xmg4: honey matched in render: drawing body wood median BGR 90/149/210 vs render 106/162/218 at (90,140,186) -> scaled
    mp = cv2.imread(f'{D}/white_maple_veneer/white_maple_veneer_diff_2k.jpg'); mp = cv2.resize(mp, (int(os.environ.get('XMG_TEX', 1024)),) * 2, interpolation=cv2.INTER_AREA)
    paths['GuitarNeck'] = f'{T}/xmg_neck_maple.png'; cv2.imwrite(paths['GuitarNeck'], _tint(mp, (84, 138, 190), keep=0.6))    # amber vintage maple, matched to the body
    rw = cv2.imread(f'{D}/rosewood_veneer_02/rosewood_veneer_02_diff_2k.jpg'); rw = cv2.resize(rw, (int(os.environ.get('XMG_TEX', 1024)),) * 2, interpolation=cv2.INTER_AREA)
    paths['GuitarBoard'] = f'{T}/xmg_board_rosewood.png'; cv2.imwrite(paths['GuitarBoard'], _tint(rw, (32, 48, 74), keep=2.2))   # dark rosewood
    # xmg4: flat navy nylon webbing (procedural: lengthwise warp ribs ~1 mm, faint weft, darker woven edges); navy as drawn (BGR 78/56/40; xmgf13: x0.82, it read slate grey in the 3/4 key light)
    n = 512; v = np.arange(n)[:, None] / n; u = np.arange(n)[None, :] / n; rng = np.random.default_rng(3)
    face = (v * 4) % 1.0                                                   # ribbon UV: 4 bands across v (outer/inner faces, two halves each)
    warp = 0.5 + 0.5 * np.cos(2 * np.pi * face * 50 / 2)                     # ~1 mm ribs across the 50 mm width (half width per band)
    weft = 0.5 + 0.5 * np.cos(2 * np.pi * u * 400)                           # ~1 mm weft over the 0.40 m tile
    noise = cv2.GaussianBlur(rng.normal(0, 1, (n, n)).astype(np.float32), (0, 0), 1.2)
    L = 1 - 0.10 * warp - 0.04 * weft + 0.03 * noise
    edge = np.minimum(face, 1 - face); L = L * np.where(((v * 4) % 2.0 < 1.0) & (face < 0.06), 0.85, 1.0)
    web = np.clip(np.array([64, 46, 32], np.float32)[None, None] * L[..., None], 0, 255).astype(np.uint8)
    paths['GuitarStrap'] = f'{T}/xmg_strap_webbing.png'; cv2.imwrite(paths['GuitarStrap'], web)
    return paths
MAT = {'GuitarBody': dict(tex=True, pbrMetallicRoughness=dict(metallicFactor=0.0, roughnessFactor=0.45)),
       'GuitarNeck': dict(tex=True, pbrMetallicRoughness=dict(metallicFactor=0.0, roughnessFactor=0.5)),
       'GuitarBoard': dict(tex=True, pbrMetallicRoughness=dict(metallicFactor=0.0, roughnessFactor=0.7)),
       'GuitarGuard': dict(pbrMetallicRoughness=dict(baseColorFactor=[0.70, 0.60, 0.49, 1.0], metallicFactor=0.0, roughnessFactor=0.55)),
       'GuitarMetal': dict(pbrMetallicRoughness=dict(baseColorFactor=[0.42, 0.43, 0.45, 1.0], metallicFactor=0.7, roughnessFactor=0.35)),
       'GuitarBlack': dict(pbrMetallicRoughness=dict(baseColorFactor=[0.03, 0.03, 0.03, 1.0], metallicFactor=0.0, roughnessFactor=0.8)),
       'GuitarPick': dict(pbrMetallicRoughness=dict(baseColorFactor=[0.06, 0.035, 0.025, 1.0], metallicFactor=0.0, roughnessFactor=0.45)),   # dark tortoise-brown pick
       'GuitarBuckle': dict(pbrMetallicRoughness=dict(baseColorFactor=[0.16, 0.16, 0.17, 1.0], metallicFactor=0.6, roughnessFactor=0.45)),
       'GuitarStrap': dict(tex=True, pbrMetallicRoughness=dict(metallicFactor=0.0, roughnessFactor=0.9))}
if __name__ == '__main__':
    P = parts(); allv = np.concatenate([p['V'] for p in P])
    print('local bbox', allv.min(0).round(3), allv.max(0).round(3), 'length m', round(float(np.ptp(allv[:, 0])), 4))
    for p in P: print(p['name'], len(p['V']), len(p['F']))
    print({k: (np.round(v, 4).tolist() if hasattr(v, 'shape') else (np.round(v, 4).tolist() if isinstance(v, list) else round(v, 4))) for k, v in FEAT.items()})
    print(textures())

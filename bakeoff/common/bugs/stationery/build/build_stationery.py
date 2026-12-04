# Build the five STATIONERY bugs (Pin, Clip, Nib, Link (+ follower link), Bulb) on the proxy dancer skeleton. Rerunnable, CPU only:
#   /home/jade/opt/blender-4.5.17-linux-x64/blender -b --factory-startup --python bakeoff/common/bugs/stationery/build/build_stationery.py \
#       [-- --only pin,clip --state friend|drawer|both --blend]
# Writes bakeoff/common/bugs/stationery/<name>.glb (befriended) + <name>_drawer.glb (graphite dust + fault_* meshes),
# link_seg_{1..4}.glb (+ link_seg_drawer.glb), stationery.json (parts, bones, notes).
#
# Skeleton: IMPORTED from ../../build/build_bugs.py (BONES table, build_armature, bind): identical bone names, hierarchy, rest joints,
# rolls and per-bug scale to the proxies (pin = ladybug 0.70/0.90, clip = beetle, nib = moth, link = caterpillar, bulb = firefly).
# The follower link uses the caterpillar_seg mini skeleton (same table as build_bugs.build_segment).
# Frame (glTF): metres, +Y up, faces +Z, left = +X, soles at y = 0, root node "Armature". Geometry below is written in glTF coords at the
# shared design height H0 = 0.90 and converted with build_bugs.G (glTF -> Blender); bind() scales Pin by 0.70/0.90.
import bpy, bmesh, math, os, sys, json, random
from mathutils import Vector, Matrix, Quaternion

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(HERE)                                     # bakeoff/common/bugs/stationery
BUGS_BUILD = os.path.join(os.path.dirname(OUT), 'build')
_argv = sys.argv; sys.argv = [_argv[0]]                         # build_bugs parses argv at import: hide ours
sys.path.insert(0, BUGS_BUILD)
import build_bugs as BB
sys.argv = _argv
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
ONLY = argv[argv.index('--only') + 1].split(',') if '--only' in argv else None
STATES = {'both': ['friend', 'drawer'], 'friend': ['friend'], 'drawer': ['drawer']}[argv[argv.index('--state') + 1] if '--state' in argv else 'both']
SAVE_BLEND = '--blend' in argv

G = BB.G
BONES = BB.BONES
ARM_DIR = Vector(BB.ARM_DIR)
CAST = {   # stationery name -> proxy whose skeleton / anims it uses
    'pin': dict(proxy='ladybug', height=0.70), 'clip': dict(proxy='beetle', height=0.90), 'nib': dict(proxy='moth', height=0.90),
    'link': dict(proxy='caterpillar', height=0.90), 'bulb': dict(proxy='firefly', height=0.90),
}
STATE = 'friend'
V = lambda *a: Vector(a)

# ------------------------------------------------------------------ materials (real PBR; drawer state = graphite dust over the same names)
def lin(h):
    h = h.lstrip('#'); return [((int(h[i:i + 2], 16) / 255.0) ** 2.2) for i in (0, 2, 4)]
MATS = {}
def dusty(c):
    lum = 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]
    g = 0.085                                                   # graphite dust grey (linear)
    return [((x * 0.4 + lum * 0.6) * 0.5 + g * 0.5) * 0.85 for x in c]
def M(name, col, rough=0.3, metal=0.0, alpha=1.0, emit=None, estr=0.0, spec=0.5, ds=False, coat=0.0, dust=True, dust_col=None):
    if name in MATS: return MATS[name]
    c = lin(col)
    if STATE == 'drawer' and dust:
        c = lin(dust_col) if dust_col else dusty(c); rough = min(1.0, max(rough + 0.35, 0.62)); metal *= 0.45; coat = 0.0
        estr = 0.0 if emit else estr
        if alpha < 1.0: alpha = min(1.0, alpha + 0.30)
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = c + [1.0]; b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal; b.inputs['Specular IOR Level'].default_value = spec
    if coat: b.inputs['Coat Weight'].default_value = coat; b.inputs['Coat Roughness'].default_value = 0.05
    if emit:
        b.inputs['Emission Color'].default_value = lin(emit) + [1.0]; b.inputs['Emission Strength'].default_value = estr
    if alpha < 1.0:
        b.inputs['Alpha'].default_value = alpha
        m.surface_render_method = 'BLENDED'
        try: m.blend_method = 'BLEND'
        except Exception: pass
    m.use_backface_culling = not ds
    m.diffuse_color = c + [alpha]
    MATS[name] = m; return m

# ------------------------------------------------------------------ geometry helpers (glTF coords in)
def new_obj(name, bm, mats, smooth=True, sharp=None, recalc=True):
    if recalc: bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    if recalc and bm.faces and all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True) < 0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces[:])          # closed mesh came out inside-out: point normals outward
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for m in mats: me.materials.append(m)
    for p in me.polygons: p.use_smooth = smooth
    if sharp: me.set_sharp_from_angle(angle=math.radians(sharp))
    ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob)
    return ob
def bm_mesh(verts, faces, mids=None):
    bm = bmesh.new(); vs = [bm.verts.new(G(*v)) for v in verts]
    for i, f in enumerate(faces):
        try:
            fa = bm.faces.new([vs[k] for k in f])
            if mids: fa.material_index = mids[i]
        except ValueError: pass
    return bm
def frame(n, up=(0, 1, 0)):
    n = Vector(n).normalized(); u = Vector(up).cross(n)
    if u.length < 1e-6: u = Vector((1, 0, 0)).cross(n)
    u.normalize(); v = n.cross(u); return u, v, n           # u = right-ish (+X when n = +Z), v = up
def ss(x): x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)

def resample(pts, step):
    pts = [Vector(p) for p in pts]; out = [pts[0]]
    for a, b in zip(pts[:-1], pts[1:]):
        L = (b - a).length; n = max(1, int(math.ceil(L / step)))
        for k in range(1, n + 1): out.append(a.lerp(b, k / n))
    return out
def chaikin(pts, it=2):
    P = [Vector(p) for p in pts]
    for _ in range(it):
        Q = [P[0]]
        for a, b in zip(P[:-1], P[1:]): Q += [a.lerp(b, 0.25), a.lerp(b, 0.75)]
        Q.append(P[-1]); P = Q
    return P
def tube_bm(bm, pts, r, sides=12, step=0.006, caps=True, rfun=None, mid=0):
    """sweep a circle along a polyline (glTF pts); parallel transport frames; returns ring list"""
    P = resample(pts, step); n = len(P)
    SP = [0.0]
    for a, b in zip(P[:-1], P[1:]): SP.append(SP[-1] + (b - a).length)
    lay = bm.verts.layers.float.get('wire_s') or bm.verts.layers.float.new('wire_s')
    T = [(P[min(i + 1, n - 1)] - P[max(i - 1, 0)]).normalized() for i in range(n)]
    ref = Vector((0, 0, 1)) if abs(T[0].z) < 0.9 else Vector((1, 0, 0))
    N = T[0].cross(ref).normalized(); rings = []
    for i in range(n):
        if i > 0:
            q = T[i - 1].rotation_difference(T[i]); N = (q @ N); N = (N - T[i] * N.dot(T[i])).normalized()
        B = T[i].cross(N); rr = rfun(i / (n - 1)) if rfun else r
        ring = [bm.verts.new(G(*(P[i] + (N * math.cos(2 * math.pi * k / sides) + B * math.sin(2 * math.pi * k / sides)) * rr))) for k in range(sides)]
        for vv in ring: vv[lay] = SP[i] + 1.0          # +1: 0 means 'not a wire vertex'
        rings.append(ring)
    for a, b in zip(rings[:-1], rings[1:]):
        for k in range(sides):
            f = bm.faces.new((a[k], a[(k + 1) % sides], b[(k + 1) % sides], b[k])); f.material_index = mid
    if caps:
        for ring, p, sv in ((rings[0], P[0], SP[0]), (rings[-1], P[-1], SP[-1])):
            c = bm.verts.new(G(*p)); c[lay] = sv + 1.0
            for k in range(sides):
                f = bm.faces.new((ring[k], ring[(k + 1) % sides], c)); f.material_index = mid
    return P
def tube(name, pts, r, mat, **kw):
    bm = bmesh.new(); tube_bm(bm, pts, r, **kw); return new_obj(name, bm, [mat])
def lathe_bm(bm, prof, seg=48, c=(0, 0, 0), axis_q=None, mid_fn=None, close=True):
    """revolve [(r, y)] about the +Y axis through c; axis_q rotates (glTF) about c"""
    rows = []
    for (r, y) in prof:
        if r < 1e-6: rows.append([(0.0, y, 0.0)])
        else: rows.append([(r * math.cos(2 * math.pi * k / seg), y, r * math.sin(2 * math.pi * k / seg)) for k in range(seg)])
    def X(p):
        p = Vector(p)
        if axis_q: p = axis_q @ p
        return G(*(p + Vector(c)))
    R = [[bm.verts.new(X(p)) for p in row] for row in rows]
    for i in range(len(R) - 1):
        a, b = R[i], R[i + 1]; mid = mid_fn(i) if mid_fn else 0
        if len(a) == 1 and len(b) == 1: continue
        if len(a) == 1:
            for k in range(seg): bm.faces.new((a[0], b[(k + 1) % seg], b[k])).material_index = mid
        elif len(b) == 1:
            for k in range(seg): bm.faces.new((a[k], a[(k + 1) % seg], b[0])).material_index = mid
        else:
            for k in range(seg): bm.faces.new((a[k], a[(k + 1) % seg], b[(k + 1) % seg], b[k])).material_index = mid
    if close:
        for row in (R[0], R[-1]):
            if len(row) > 2: bm.faces.new(row)
    return R
def lathe(name, prof, mats, seg=48, c=(0, 0, 0), axis_q=None, mid_fn=None, sharp=None, close=True):
    bm = bmesh.new(); lathe_bm(bm, prof, seg, c, axis_q, mid_fn, close); return new_obj(name, bm, mats, sharp=sharp)
def disc_bm(bm, c, n, r, th, seg=32, mid=0, rx=None):
    u, v, n = frame(n); rx = rx or r
    pts = lambda off: [Vector(c) + n * off + u * (rx * math.cos(2 * math.pi * k / seg)) + v * (r * math.sin(2 * math.pi * k / seg)) for k in range(seg)]
    a = [bm.verts.new(G(*p)) for p in pts(0)]; b = [bm.verts.new(G(*p)) for p in pts(th)]
    bm.faces.new(a[::-1]).material_index = mid; bm.faces.new(b).material_index = mid
    for k in range(seg): bm.faces.new((a[k], a[(k + 1) % seg], b[(k + 1) % seg], b[k])).material_index = mid
def disc(name, c, n, r, th, mat, seg=32):
    bm = bmesh.new(); disc_bm(bm, c, n, r, th, seg); return new_obj(name, bm, [mat], sharp=40)
def ellipsoid(name, c, r, mat, seg=40, ring=24, cut=None):
    return BB.ellipsoid(name, c, r, mat, seg=seg, ring=ring, cut=cut)
def transform_obj(ob, Mg, pivot=(0, 0, 0)):
    """apply a glTF-space rotation matrix (3x3) about a glTF pivot to the mesh data"""
    Pb = G(*pivot); C = Matrix(((1, 0, 0), (0, 0, -1), (0, 1, 0)))   # gltf->blender basis
    Rb = C @ Mg @ C.inverted()
    ob.data.transform(Matrix.Translation(Pb) @ Rb.to_4x4() @ Matrix.Translation(-Pb))
def rotg(axis, deg): return Matrix.Rotation(math.radians(deg), 3, Vector(axis))
def translate_obj(ob, d): ob.data.transform(Matrix.Translation(G(*d)))

# ------------------------------------------------------------------ weights (functions of the glTF vertex position)
def rigid(b): return lambda p: {b: 1.0}
def chain(keys, bones, blends, path=None, step=0.006):
    """weights along a wire: bone i owns the stretch between keys i and i+1, cross-faded over +-blends at each joint. With path
    (the tube's own dense centreline) vertices are parametrised by their nearest centreline point (no jumps at corners) and each key
    by its nearest centreline point."""
    K = [Vector(k) for k in keys]
    if path is not None:
        P = resample(path, step); SP = [0.0]
        for a, b in zip(P[:-1], P[1:]): SP.append(SP[-1] + (b - a).length)
        def s_of(p):
            best = (1e9, 0.0)
            for i in range(len(P) - 1):
                a, b = P[i], P[i + 1]; ab = b - a; t = max(0.0, min(1.0, (p - a).dot(ab) / max(ab.length_squared, 1e-12)))
                d = (p - (a + ab * t)).length
                if d < best[0]: best = (d, SP[i] + t * ab.length)
            return best[1]
        L = [s_of(k) for k in K]
    else:
        L = [0.0]
        for a, b in zip(K[:-1], K[1:]): L.append(L[-1] + (b - a).length)
        def s_of(p):
            best = (1e9, 0.0)
            for i in range(len(K) - 1):
                a, b = K[i], K[i + 1]; ab = b - a; t = max(0.0, min(1.0, (p - a).dot(ab) / max(ab.length_squared, 1e-12)))
                d = (p - (a + ab * t)).length
                if d < best[0]: best = (d, L[i] + t * ab.length)
            return best[1]
    n = len(bones)
    def f(p, ws=None):
        s = (ws - 1.0) if (ws and path is not None) else s_of(Vector(p)); out = {}
        for i, bn in enumerate(bones):
            w = 1.0
            if i > 0: w *= ss((s - L[i] + blends[i - 1]) / (2 * blends[i - 1]))
            if i < n - 1: w *= ss((L[i + 1] - s + blends[i]) / (2 * blends[i]))
            out[bn] = out.get(bn, 0.0) + w
        return out
    return f
def nearest(bones, power=3.0):
    segs = {bn: (Vector(BONES[bn][0]), Vector(BONES[bn][1])) for bn in bones}
    def f(p):
        p = Vector(p); out = {}
        for bn, (a, b) in segs.items():
            ab = b - a; t = max(0.0, min(1.0, (p - a).dot(ab) / max(ab.length_squared, 1e-12)))
            out[bn] = 1.0 / ((p - (a + ab * t)).length + 0.01) ** power
        return out
    return f
def apply_weights(ob, f):
    vg = {}; at = ob.data.attributes.get('wire_s'); import inspect
    takes_s = 'ws' in inspect.signature(f).parameters
    for v in ob.data.vertices:
        p = (v.co.x, v.co.z, -v.co.y)
        ws = f(p, at.data[v.index].value) if (takes_s and at is not None) else f(p)
        ws = sorted(((b, w) for b, w in ws.items() if w > 0), key=lambda kv: -kv[1])[:4]; tot = sum(w for _, w in ws) or 1.0
        for b, w in ws:
            if w / tot < 0.005: continue
            if b not in vg: vg[b] = ob.vertex_groups.get(b) or ob.vertex_groups.new(name=b)
            vg[b].add([v.index], w / tot, 'REPLACE')

# ------------------------------------------------------------------ the shared limb kit
def J(bn, side=1):
    p = BONES[bn if side > 0 else bn.replace('Left', 'Right')][0]; return Vector(p)
def wire_arm(parts, side, anchor, mat, ballmat, exit_pt=None, r=0.019):
    S = 'Left' if side > 0 else 'Right'
    a = Vector(anchor); sh, el, wr = J('LeftArm', side), J('LeftForeArm', side), J('LeftHand', side)
    d = (wr - el).normalized(); ball = wr + d * 0.046
    j0 = Vector(exit_pt) if exit_pt else sh
    keys = [a, j0, el, wr, ball]; path = chaikin(keys, 3)
    parts.append((tube('arm_' + S, path, r, mat), chain(keys, [S + 'Shoulder', S + 'Arm', S + 'ForeArm', S + 'Hand'], [0.03, 0.05, 0.035], path), 'body'))
    # map pin hand: glossy ball + short steel pin stub
    parts.append((ellipsoid('hand_' + S, tuple(ball), (0.042, 0.042, 0.042), ballmat, seg=32, ring=18), rigid(S + 'Hand'), 'body'))
    bm = bmesh.new(); s0 = ball + d * 0.025; s1 = ball + d * 0.074
    tube_bm(bm, [s0, s1], 0.0058, sides=10, caps=False, rfun=lambda t: 0.0058 if t < 0.8 else 0.0058 * max(0.08, (1 - t) / 0.2))
    parts.append((new_obj('pinstub_' + S, bm, [M('steel', '#c9cbd0', rough=0.22, metal=1.0)]), rigid(S + 'Hand'), 'body'))
def cap_eraser_bm(bm, cx, heel_z=-0.045, toe_z=0.115, W=(0.094, 0.068), Hh=(0.078, 0.036), wall=0.011, sleeve=0.034, scale=1.0, mid_hole=1):
    """pink pencil-cap eraser lying on its side as a shoe: wide open sleeve at the heel, tapering wedge to the toe, flat sole at y = 0"""
    def loop(z, w, h, rc, inset=0.0, ybase=0.0):
        w -= 2 * inset; h -= 2 * inset; rc = max(0.003, rc - inset); pts = []
        for cx_, cy_, a0 in ((w / 2 - rc, h - rc, 0), (-w / 2 + rc, h - rc, 90), (-w / 2 + rc, rc, 180), (w / 2 - rc, rc, 270)):
            for k in range(5):
                a = math.radians(a0 + 90 * k / 4); pts.append((cx + (cx_ + rc * math.cos(a)) * scale, (ybase + inset + cy_ + rc * math.sin(a)) * scale, z * scale))
        return pts
    rc = 0.014; secs = []; nz = 8
    for i in range(nz + 1):
        t = i / nz; z = heel_z + (toe_z - heel_z) * t
        w = W[0] + (W[1] - W[0]) * t; h = Hh[0] + (Hh[1] - Hh[0]) * (t ** 1.3)
        if i == nz: w *= 0.93; h *= 0.9
        secs.append(loop(z, w, h, rc + (0.006 * t)))
    tipc = (cx * scale, Hh[1] * 0.45 * scale, (toe_z + 0.008) * scale)
    inner_open = loop(heel_z, W[0], Hh[0], rc, inset=wall); inner_bot = loop(heel_z + sleeve, W[0] - 0.004, Hh[0] - 0.008, rc, inset=wall)
    L = [inner_bot, inner_open] + secs
    VS = [[bm.verts.new(G(*p)) for p in lp] for lp in L]; n = len(L[0])
    f = bm.faces.new(VS[0]); f.material_index = mid_hole
    for i in range(len(VS) - 1):
        a, b = VS[i], VS[i + 1]
        for k in range(n):
            fa = bm.faces.new((a[k], a[(k + 1) % n], b[(k + 1) % n], b[k])); fa.material_index = mid_hole if i == 0 else 0
    tc = bm.verts.new(G(*tipc))
    for k in range(n): bm.faces.new((VS[-1][k], VS[-1][(k + 1) % n], tc)).material_index = 0
def shoes(parts, foot_bones=True, x=0.077, scale=1.0, prefix='shoe_', bones=None):
    pink = M('cap_eraser', '#f07fa2', rough=0.82, spec=0.3); hole = M('cap_eraser_inner', '#b85570', rough=0.9, spec=0.2)
    for side in (1, -1):
        S = 'Left' if side > 0 else 'Right'
        bm = bmesh.new(); cap_eraser_bm(bm, side * x, scale=scale)
        ob = new_obj(prefix + S, bm, [pink, hole], sharp=50)
        parts.append((ob, nearest(bones[S] if bones else [S + 'Foot', S + 'ToeBase'], 3.0), 'body'))
def wire_leg(parts, side, anchor, mat, root='Spine2', r=0.021):
    S = 'Left' if side > 0 else 'Right'
    a = Vector(anchor); hp, kn, an = J('LeftUpLeg', side), J('LeftLeg', side), J('LeftFoot', side)
    end = an + Vector((0, -0.022, 0.006))
    keys = [a, hp, kn, an, end]; L0 = (hp - a).length
    path = chaikin(keys, 3)
    parts.append((tube('leg_' + S, path, r, mat), chain(keys, [root, S + 'UpLeg', S + 'Leg', S + 'Foot'], [max(0.02, min(0.6 * L0, 0.10)), 0.05, 0.02], path), 'body'))

# googly eyes: clear dome over a white disc + a loose black pupil disc (separate mesh on the eye bone)
def googly(parts, side, c, n, R, pupil_off=(0.0, 0.0)):
    S = 'L' if side > 0 else 'R'; E = 'LeftEye' if side > 0 else 'RightEye'
    white = M('googly_white', '#f6f5f1', rough=0.45, dust=False if STATE == 'friend' else True)
    dome = M('googly_dome', '#000000', rough=0.03, alpha=0.30, spec=1.0, ds=False, dust=False)   # black base: adds only gloss over the pupil
    blk = M('googly_pupil', '#050506', rough=0.45, spec=0.3, dust=False)
    u, v, n = frame(n); c = Vector(c)
    bm = bmesh.new(); disc_bm(bm, c, n, R, 0.006, seg=40, mid=0)
    # dome: spherical cap from the rim (c + n*0.006) up to height 0.42 R
    h = 0.42 * R; rs = (R * R + h * h) / (2 * h); base = c + n * 0.006; ctr = base + n * (h - rs)
    rows = []
    for i in range(9):
        a0 = math.asin(min(1.0, R * 1.01 / rs)); a = a0 * (1 - i / 8)
        rr, hh = rs * math.sin(a), rs * math.cos(a)
        rows.append([bm.verts.new(G(*(ctr + n * hh + (u * math.cos(2 * math.pi * k / 40) + v * math.sin(2 * math.pi * k / 40)) * rr))) for k in range(40)] if i < 8 else [bm.verts.new(G(*(ctr + n * rs)))])
    for i in range(8):
        a, b = rows[i], rows[i + 1]
        for k in range(40):
            if len(b) == 1: bm.faces.new((a[k], a[(k + 1) % 40], b[0])).material_index = 1
            else: bm.faces.new((a[k], a[(k + 1) % 40], b[(k + 1) % 40], b[k])).material_index = 1
    parts.append((new_obj('eye_' + S, bm, [white, dome]), rigid('Spine2'), 'eye_' + S))
    pc = c + n * 0.0072 + u * (pupil_off[0] * R) + v * (pupil_off[1] * R)
    bm = bmesh.new(); disc_bm(bm, pc, n, 0.52 * R, 0.0035, seg=32)
    parts.append((new_obj('pupil_' + S, bm, [blk]), rigid(E), 'pupil_' + S))
def mouth(parts, c, n, w=0.036, weight=None):
    dark = M('mouth', '#3b0c14', rough=0.4); tongue = M('tongue', '#ef7f95', rough=0.45)
    u, v, n = frame(n); c = Vector(c); bm = bmesh.new()
    def shape(off, sx, sy, mid, dz):
        pts = [Vector(c) + n * dz + u * (sx * w * (1 - 2 * k / 16)) + v * off for k in range(17)]
        pts += [Vector(c) + n * dz + u * (sx * w * math.cos(math.pi + math.pi * k / 16)) + v * (off - sy * w * math.sin(math.pi * k / 16)) for k in range(1, 16)]
        return pts
    for pts, mid, dz in ((shape(0.0, 1.0, 0.78, 0, 0.0), 0, 0.0),):
        a = [bm.verts.new(G(*p)) for p in pts]; b = [bm.verts.new(G(*(p + n * 0.004))) for p in pts]
        bm.faces.new(a[::-1]).material_index = mid; bm.faces.new(b).material_index = mid
        for k in range(len(a)): bm.faces.new((a[k], a[(k + 1) % len(a)], b[(k + 1) % len(a)], b[k])).material_index = mid
    disc_bm(bm, c + n * 0.0042 - v * (0.50 * w), n, 0.24 * w, 0.0015, seg=24, mid=1, rx=0.42 * w)
    parts.append((new_obj('mouth', bm, [dark, tongue], sharp=40), weight or rigid('Spine2'), 'body'))

# ------------------------------------------------------------------ the five
EYE_Y = 0.735
def pupils(side):
    if STATE == 'friend': return (0.0, -0.05)
    return (-0.35, -0.38) if side > 0 else (0.30, 0.36)        # drawer: loose, rolled apart

def build_pin(parts):
    red = M('pin_red', '#d3121a', rough=0.16, spec=0.6, coat=0.6); blk = M('pin_dot', '#0e0d10', rough=0.2)
    steel = M('steel', '#c9cbd0', rough=0.22, metal=1.0)
    C, RX, RY, RZ = (0, 0.50, 0), 0.27, 0.40, 0.25
    def onD(d):
        d = Vector(d).normalized(); k = 1 / math.sqrt((d.x / RX) ** 2 + (d.y / RY) ** 2 + (d.z / RZ) ** 2); p = Vector(C) + d * k
        n = Vector((d.x / RX ** 2, d.y / RY ** 2, d.z / RZ ** 2)).normalized(); return p, n
    prof = [(0.0, 0.435), (0.225, 0.435), (0.248, 0.440), (0.262, 0.458), (0.268, 0.485)]
    for i in range(1, 25):
        a = math.radians(90 * i / 24); prof.append((RX * math.cos(a), C[1] + RY * math.sin(a)))
    prof[-1] = (0.0, C[1] + RY)
    # lathe makes a circle of radius r: squash z to the RZ/RX ellipse
    ob = lathe('dome', prof, [red], seg=64, close=False); ob.data.transform(Matrix.Diagonal((1, RZ / RX, 1, 1)))
    parts.append((ob, rigid('Spine2'), 'body'))
    # steel point out of the back ("tail"): shank + cone
    q = Quaternion(Vector((1, 0, 0)), math.radians(-90))     # +Y -> -Z
    parts.append((lathe('point', [(0.0, -0.17), (0.024, -0.17), (0.024, -0.27), (0.020, -0.285), (0.0, -0.45)], [steel], seg=24,
                        c=(0, 0.66, 0), axis_q=Quaternion(Vector((1, 0, 0)), math.radians(90)), sharp=35), rigid('Spine2'), 'body'))
    # dots on fixed "slots" (front-left/right, sides, back); the fault moves one slot over
    slots = [(0.55, 0.70, 0.45), (-0.55, 0.70, 0.45), (0.95, 0.25, 0.10), (-0.95, 0.25, 0.10), (0.70, 0.30, -0.65), (-0.70, 0.30, -0.65),
             (0.0, 0.85, -0.50), (0.30, 0.95, 0.05), (-0.30, 0.95, 0.05), (0.85, 0.05, 0.55), (-0.85, 0.05, 0.55)]
    used = list(range(len(slots)))
    if STATE == 'drawer': used.remove(0)          # dot 0 slid one place over (to slot 11, between slots 0 and 7)
    for i in used:
        p, n = onD(slots[i]); parts.append((disc('dot%d' % i, p - n * 0.002, n, 0.036, 0.004, blk), rigid('Spine2'), 'body'))
    if STATE == 'drawer':
        slid = Vector(slots[0]).lerp(Vector(slots[7]), 0.62) + Vector((0.08, 0.05, -0.05))
        p, n = onD(slid); parts.append((disc('fault_dot_slid', p - n * 0.002, n, 0.036, 0.004, blk), rigid('Spine2'), 'fault_dot_slid'))
        # the clean trail it left in the dust: a brighter red smear from the slot it belongs in
        p0, n0 = onD(slots[0]); bm = bmesh.new()
        for k in range(7):   # clean (un-dusted) red where the dot sat + the streak it wiped on its way one slot over
            t = 0.8 * k / 6; pp, nn = onD(Vector(slots[0]).lerp(slid, t)); disc_bm(bm, pp - nn * 0.0005, nn, (0.040 if k == 0 else 0.026 * (1 - 0.4 * t)), 0.0028, seg=24)
        parts.append((new_obj('fault_dot_trail', bm, [M('pin_red_clean', '#d3121a', rough=0.16, spec=0.6, dust=False)]), rigid('Spine2'), 'fault_dot_trail'))
        # white paper hole-reinforcement ring stuck crooked one slot off its dot (dot 1 sits at slot 1; the ring sits at slot 8 side)
        rp = Vector(slots[1]).lerp(Vector(slots[8]), 0.55); p, n = onD(rp)
        u, v, nn = frame(n); tilt = Matrix.Rotation(math.radians(14), 3, u)
        bm = bmesh.new(); seg = 40; ri, ro = 0.040, 0.066
        A = [bm.verts.new(G(*(p + tilt @ ((u * math.cos(2 * math.pi * k / seg) + v * math.sin(2 * math.pi * k / seg)) * ro) + n * 0.004))) for k in range(seg)]
        B = [bm.verts.new(G(*(p + tilt @ ((u * math.cos(2 * math.pi * k / seg) + v * math.sin(2 * math.pi * k / seg)) * ri) + n * 0.004))) for k in range(seg)]
        A2 = [bm.verts.new(G(*(p + tilt @ ((u * math.cos(2 * math.pi * k / seg) + v * math.sin(2 * math.pi * k / seg)) * ro) + n * 0.0065))) for k in range(seg)]
        B2 = [bm.verts.new(G(*(p + tilt @ ((u * math.cos(2 * math.pi * k / seg) + v * math.sin(2 * math.pi * k / seg)) * ri) + n * 0.0065))) for k in range(seg)]
        for k in range(seg):
            k1 = (k + 1) % seg
            for X, Y in ((A, B), (B2, A2), (A2, A), (B, B2)): bm.faces.new((X[k], X[k1], Y[k1], Y[k]))
        parts.append((new_obj('fault_reinforcement_ring', bm, [M('paper_ring', '#f3f1ea', rough=0.92, spec=0.2, dust=False)], sharp=60), rigid('Spine2'), 'fault_reinforcement_ring'))
    # eyes + mouth on the dome front
    for side in (1, -1):
        p, n = onD((side * 0.25, (EYE_Y - C[1]) / RY * 1.25, 0.85)); c = Vector((side * 0.056, EYE_Y, p.z))
        n2 = (n + Vector((0, 0, 1))).normalized(); googly(parts, side, c - n2 * 0.006, n2, 0.054, pupils(side))
    p, n = onD((0, 0.18, 1)); mouth(parts, p + n * 0.001 + Vector((0, 0.02, 0)), n, 0.044)
    vin = M('pin_wire', '#d01c20', rough=0.28, spec=0.5); ball = M('mappin_chrome', '#dfe1e6', rough=0.06, metal=1.0)
    for side in (1, -1):
        wire_arm(parts, side, (side * 0.05, 0.47, 0.0), vin, ball)
        wire_leg(parts, side, (side * 0.07, 0.46, 0.0), vin)
    shoes(parts)

def build_clip(parts):
    blk = M('clip_black', '#121214', rough=0.24, metal=0.25, spec=0.6, coat=0.3)
    chrome = M('chrome', '#e8e9ec', rough=0.06, metal=1.0)
    W2 = 0.150; yb, ya = 0.445, 0.80; zb = 0.112; th = 0.009
    # three plates of sprung steel: base (spine) + front jaw + back jaw, open sides (triangle profile reads from the side)
    def plate(name, p0, p1, extra=0.0):
        p0, p1 = Vector(p0), Vector(p1); d = (p1 - p0).normalized(); nrm = Vector((0, -d.z, d.y)) if True else None
        bm = bmesh.new(); pts = []
        for (y, z) in ((p0.y, p0.z), (p1.y, p1.z)):
            pts.append((y, z))
        # thin box from the YZ segment, extruded along X
        n2 = Vector((0, d.z, -d.y)).normalized() * th
        Q = [p0 - n2 * 0.5, p1 - n2 * 0.5, p1 + n2 * 0.5, p0 + n2 * 0.5]
        vs = [bm.verts.new(G(x, q.y, q.z)) for x in (-W2, W2) for q in Q]
        for f in ((0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)): bm.faces.new([vs[i] for i in f])
        bmesh.ops.bevel(bm, geom=bm.edges[:], offset=0.0035, segments=2, affect='EDGES', profile=0.5)
        return new_obj(name, bm, [blk], sharp=35)
    ap_f = (0, ya, 0.018); ap_b = (0, ya, -0.018)
    parts.append((plate('clip_base', (0, yb, -zb), (0, yb, zb)), rigid('Spine2'), 'body'))
    parts.append((plate('clip_front', (0, yb + 0.004, zb), ap_f), rigid('Spine2'), 'body'))
    parts.append((plate('clip_back', (0, yb + 0.004, -zb), ap_b), rigid('Spine2'), 'body'))
    # rounded bends at the base corners and the rolled edges at the jaws (hold the handles)
    for z in (zb, -zb):
        bm = bmesh.new(); tube_bm(bm, [(-W2, yb + 0.004, z), (W2, yb + 0.004, z)], 0.0085, sides=16)
        parts.append((new_obj('clip_bend', bm, [blk]), rigid('Spine2'), 'body'))
    for z in (0.024, -0.024):
        bm = bmesh.new(); tube_bm(bm, [(-W2, ya + 0.006, z), (W2, ya + 0.006, z)], 0.0135, sides=18)
        parts.append((new_obj('clip_roll', bm, [blk]), rigid('Spine2'), 'body'))
    # handles: chrome keyhole loops; left handle in the front roll, right in the back roll.  Spring_AntennaL*/R* drive them.
    def handle(side, tilt):
        z = 0.024 if side > 0 else -0.024; xo, xi = side * 0.132, side * 0.022; xc = side * 0.077
        loopc = Vector((xc, 1.085, z)); rr = 0.058
        pts = [Vector((xo - side * 0.006, ya + 0.006, z)), Vector((xo, ya + 0.030, z)), Vector((xc + side * 0.020, 1.020, z))]
        # go around the top of the loop from the outer neck point to the inner neck point
        A0 = math.atan2(1.020 - loopc.y, (xc + side * 0.020) - loopc.x); A1 = math.atan2(1.020 - loopc.y, (xc - side * 0.020) - loopc.x)
        if side > 0:
            while A1 < A0: A1 += 2 * math.pi
        else:
            while A1 > A0: A1 -= 2 * math.pi
        for k in range(1, 40):
            a = A0 + (A1 - A0) * k / 40; pts.append(Vector((loopc.x + rr * math.cos(a), loopc.y + rr * math.sin(a), z)))
        pts += [Vector((xc - side * 0.020, 1.020, z)), Vector((xi, ya + 0.030, z)), Vector((xi + side * 0.006, ya + 0.006, z))]
        bm = bmesh.new(); tube_bm(bm, chaikin(pts, 2), 0.0085, sides=12)
        ob = new_obj('handle_' + ('L' if side > 0 else 'R'), bm, [chrome])
        piv = Vector((side * 0.077, ya + 0.006, z))
        if tilt: transform_obj(ob, rotg((0, 0, 1), tilt), piv)
        A = 'Spring_AntennaL' if side > 0 else 'Spring_AntennaR'
        def wf(p, A=A, piv=piv):
            h = (Vector(p) - piv).length; w1 = ss((h - 0.02) / 0.09); w2 = 0.45 * ss((h - 0.20) / 0.10)
            return {'Spine2': 1 - w1, A + '1': w1 * (1 - w2), A + '2': w1 * w2}
        parts.append((ob, wf, 'handle_' + ('L' if side > 0 else 'R')))
        return ob
    jam = 27.0 if STATE == 'drawer' else 0.0
    handle(1, jam); handle(-1, -jam)
    if STATE == 'drawer':
        # rubber band looped round and round the crossed handles (where they cross: x = 0, y ~ 0.95)
        band = M('rubber_band', '#b9783e', rough=0.6, spec=0.3, dust=False)
        bm = bmesh.new(); cc = Vector((0, 0.958, 0.0))
        for k, (tz, ty, sc) in enumerate(((0, 0, 1.0), (28, 12, 1.08), (-25, -10, 1.16), (55, 4, 0.96))):
            R = rotg((0, 1, 0), tz) @ rotg((1, 0, 0), ty); pts = []
            for i in range(65):
                a = 2 * math.pi * i / 64; pts.append(cc + R @ Vector((0.050 * sc * math.cos(a), 0.022 * sc * math.sin(a) * 0.6, 0.040 * sc * math.sin(a))))
            tube_bm(bm, pts, 0.0058, sides=8, caps=False)
        parts.append((new_obj('fault_rubber_band', bm, [band]), lambda p: {'Spring_AntennaL1': 0.5, 'Spring_AntennaR1': 0.5}, 'fault_rubber_band'))
    # face on the front jaw (slopes back ~17 deg)
    nf = Vector((0, zb, ya - yb)).normalized()
    def zf(y): return zb + (0.018 - zb) * (y - yb) / (ya - yb) + th * 0.5
    for side in (1, -1): googly(parts, side, (side * 0.056, EYE_Y - 0.075, zf(EYE_Y - 0.075)), nf, 0.052, pupils(side))
    mouth(parts, (0, 0.566, zf(0.566) + 0.001), nf, 0.043)
    vin = M('clip_wire', '#17171a', rough=0.28); ball = M('mappin_brass', '#d6a647', rough=0.12, metal=1.0)
    for side in (1, -1):
        wire_arm(parts, side, (side * 0.112, yb + 0.012, 0.0), vin, ball, exit_pt=(side * 0.150, 0.441, 0.0))
        wire_leg(parts, side, (side * 0.072, yb - 0.004, 0.0), vin)
    shoes(parts)

def build_nib(parts):
    yel = M('pencil_yellow', '#f2b51a', rough=0.22, spec=0.55, coat=0.4); wood = M('pencil_wood', '#e3b07c', rough=0.72, spec=0.3)
    graph = M('graphite', '#2b2b30', rough=0.32, metal=0.55); alu = M('ferrule_alu', '#cfd2d7', rough=0.28, metal=1.0)
    pink = M('pencil_eraser', '#ee8ca2', rough=0.85, spec=0.25)
    RF = 0.085; RC = RF / math.cos(math.radians(30))
    def hexr(th):
        a = (math.degrees(th) - 60.0) % 60.0 - 30.0; return RF / math.cos(math.radians(a))     # flat face front (+Z), corners at 0/60/120..
    y0, ytip = 0.41, 0.935; ycone0 = 0.745
    def cone(y): return RC * (ytip - y) / (ytip - ycone0)
    snapped = STATE == 'drawer'; ycut = 0.835
    rows = [y0, 0.60, ycone0] + [ycone0 + (0.90 - ycone0) * k / 24 for k in range(1, 25)]
    if snapped: rows = [y for y in rows if y < ycut - 0.01] + [ycut]
    else: rows += [0.912, 0.925, ytip]
    NS = 96; rnd = random.Random(7)
    jag = [0.0] * NS
    if snapped:
        for k in range(NS): jag[k] = 0.010 * math.sin(k * 0.9) + rnd.uniform(-0.006, 0.014)
    bm = bmesh.new(); R = []
    for i, y in enumerate(rows):
        row = []
        for k in range(NS):
            th = 2 * math.pi * k / NS; yy = y + (jag[k] if (snapped and i == len(rows) - 1) else 0.0)
            r = min(hexr(th), cone(yy)) if yy > ycone0 - 1e-6 else hexr(th)
            if not snapped and yy >= ytip - 1e-6: r = 0.0
            row.append(bm.verts.new(G(r * math.cos(th), yy, r * math.sin(th))))
        R.append(row)
    for i in range(len(R) - 1):
        for k in range(NS):
            k1 = (k + 1) % NS; f = bm.faces.new((R[i][k], R[i][k1], R[i + 1][k1], R[i + 1][k]))
            th = 2 * math.pi * (k + 0.5) / NS; ym = 0.5 * (rows[i] + rows[i + 1])
            rr = cone(ym) if ym > ycone0 else 1.0
            f.material_index = 0 if rr >= hexr(th) - 0.0008 else (2 if rr < 0.021 else 1)
    bot = bm.faces.new(R[0][::-1]); bot.material_index = 0
    if snapped:
        # broken top: splintered wood ring fanning in to a graphite core snapped flush (slightly recessed)
        cy = ycut - 0.004; core = [bm.verts.new(G(0.019 * math.cos(2 * math.pi * k / NS), cy, 0.019 * math.sin(2 * math.pi * k / NS))) for k in range(NS)]
        for k in range(NS):
            k1 = (k + 1) % NS; bm.faces.new((R[-1][k], R[-1][k1], core[k1], core[k])).material_index = 1
        cc = bm.verts.new(G(0, cy - 0.003, 0))
        for k in range(NS): bm.faces.new((core[k], core[(k + 1) % NS], cc)).material_index = 2
    ob = new_obj('pencil', bm, [yel, wood, graph], sharp=28); parts.append((ob, rigid('Spine2'), 'body'))
    # aluminium ferrule (crimped rings) + pink eraser
    fp = [(0.0, 0.338), (0.081, 0.338), (0.0865, 0.342)]
    for y in (0.352, 0.364, 0.384, 0.396):
        fp += [(0.0865, y - 0.005), (0.080, y), (0.0865, y + 0.005)]
    fp += [(0.0865, 0.414), (0.083, 0.418), (0.0, 0.418)]
    parts.append((lathe('ferrule', fp, [alu], seg=64, sharp=40), rigid('Spine2'), 'body'))
    ep = [(0.0, 0.268), (0.050, 0.268), (0.068, 0.274), (0.077, 0.288), (0.079, 0.345), (0.0, 0.345)]
    parts.append((lathe('eraser', ep, [pink], seg=48), rigid('Spine2'), 'body'))
    if snapped:
        frag = M('graphite', '#2b2b30'); splm = wood
        # standing splinters round the break
        bm = bmesh.new()
        for k, (a, h, w) in enumerate(((20, 0.060, 0.024), (75, 0.040, 0.018), (140, 0.068, 0.026), (205, 0.034, 0.016), (260, 0.052, 0.020), (320, 0.046, 0.018), (110, 0.030, 0.014))):
            th = math.radians(a); r = cone(ycut) * 0.92; base = Vector((r * math.cos(th), ycut + 0.004, r * math.sin(th)))
            out = Vector((math.cos(th), 0, math.sin(th))); tan = Vector((-math.sin(th), 0, math.cos(th)))
            tip = base + Vector((0, h, 0)) + out * (0.010 + 0.004 * (k % 2))
            vs = [bm.verts.new(G(*p)) for p in (base - tan * w / 2, base + tan * w / 2, tip, base - out * 0.006)]
            for f in ((0, 1, 2), (1, 3, 2), (3, 0, 2), (0, 3, 1)): bm.faces.new([vs[i] for i in f])
        parts.append((new_obj('fault_splinters', bm, [splm], smooth=False), rigid('Spine2'), 'fault_splinters'))
        # the broken-off lead: a sharpened graphite piece stuck at an angle in the splinters
        q = Quaternion(Vector((0, 0, 1)), math.radians(-52)) @ Quaternion(Vector((1, 0, 0)), math.radians(18))
        parts.append((lathe('fault_lead_fragment', [(0.0, -0.016), (0.021, -0.016), (0.022, 0.045), (0.007, 0.088), (0.0, 0.094)], [frag], seg=20,
                            c=(0.020, ycut + 0.010, 0.022), axis_q=q, sharp=40), rigid('Spine2'), 'fault_lead_fragment'))
    # googly eyes on the front flat (overhanging its edges, like a real sticker on a pencil) + mouth
    for side in (1, -1): googly(parts, side, (side * 0.056, EYE_Y - 0.035, RF + 0.0005), (side * 0.10, 0, 1), 0.046, pupils(side))
    mouth(parts, (0, 0.625, RF + 0.0005), (0, 0, 1), 0.038)
    # curly antennae (vinyl wire) out of the wood cone -> Spring_Antenna*
    orange = M('nib_antenna', '#f08a2c', rough=0.3)
    for side in (1, -1):
        A = 'Spring_AntennaL' if side > 0 else 'Spring_AntennaR'
        p0 = Vector((side * 0.018, 0.835, -0.005)); p1 = Vector((side * 0.050, 0.88, 0.006)); p2 = Vector((side * 0.085, 0.97, 0.018)); p3 = Vector((side * 0.10, 1.03, 0.03))
        pts = [p0, p1, p2, p3]; cc = p3 + Vector((side * 0.024, 0.0, 0.0))
        for k in range(1, 46):
            a = math.pi + (-side) * 2 * math.pi * 1.4 * k / 45; rr = 0.024 * (1 - 0.55 * k / 45)
            pts.append(cc + Vector((side * rr * math.cos(a), rr * math.sin(a), 0.0)))
        cl = chaikin(pts[:4], 2) + pts[4:]; bm = bmesh.new(); tube_bm(bm, cl, 0.0072, sides=10)
        parts.append((new_obj('antenna_' + A[-1], bm, [orange]), chain([p0, Vector(BONES[A + '1'][0]), Vector(BONES[A + '2'][0]), pts[-1]],
                                                                   ['Spine2', A + '1', A + '2'], [0.02, 0.04], cl), 'body'))
    # pencil-shaving wings (wood + painted wavy rim), thin curved shells -> Spring_Wing*1/2
    limp = STATE == 'drawer'
    sw = M('shaving_wood', '#dfa66e', rough=0.75, spec=0.3, ds=True); swd = M('shaving_wood_ring', '#c98d55', rough=0.75, spec=0.3, ds=True); rim = M('shaving_rim', '#c2185b', rough=0.4, ds=True)
    rimy = M('shaving_rim_yellow', '#f2b51a', rough=0.35, ds=True)
    for side in (1, -1):
        A = 'L' if side > 0 else 'R'; apex = Vector((side * 0.030, 0.615, -0.080))
        NR, NT = 16, 132; R0, R1 = 0.035, 0.285; t0, t1 = math.radians(-62), math.radians(70)
        bm = bmesh.new(); VS = []
        for i in range(NR + 1):
            row = []
            for j in range(NT + 1):
                t = t0 + (t1 - t0) * j / NT; r = R0 + (R1 - R0) * i / NR
                if i >= NR - 1: r += 0.011 * abs(math.sin(j * math.pi / 8.0)) * (1.0 if i == NR else 0.6)   # wavy (scalloped) painted edge
                pleat = 0.016 * (r / R1) * math.sin(t * 13.0)                    # frilled like a real sharpener shaving
                x = r * math.cos(t); y = r * math.sin(t); z = -0.22 * r - 0.55 * r * r + pleat
                if limp:                                                         # droop + fold in to the back
                    t2 = t - math.radians(55); x = r * math.cos(t2) * 0.62; y = r * math.sin(t2) * 0.95; z = -0.10 * r - 0.25 * r * r
                row.append(bm.verts.new(G(*(apex + Vector((side * x, y, z))))))
            VS.append(row)
        for i in range(NR):
            for j in range(NT):
                f = bm.faces.new((VS[i][j], VS[i][j + 1], VS[i + 1][j + 1], VS[i + 1][j])); rr = R0 + (R1 - R0) * (i + 0.5) / NR
                f.material_index = 1 if i >= NR - 1 else (2 if i == NR - 2 else (3 if i % 3 == 1 else 0))
        ob = new_obj('wing_' + A, bm, [sw, rim, rimy, swd])
        W1, W2 = 'Spring_Wing%s1' % A, 'Spring_Wing%s2' % A
        parts.append((ob, (lambda ap: (lambda p: (lambda h: {'Spine2': 1 - ss((h - 0.01) / 0.06), W1: ss((h - 0.01) / 0.06) * (1 - ss((h - 0.10) / 0.12)),
                                                              W2: ss((h - 0.01) / 0.06) * ss((h - 0.10) / 0.12)})((Vector(p) - ap).length)))(apex), 'wing_' + A))
    vin = M('nib_wire', '#f2b51a', rough=0.28); ball = M('mappin_brass', '#d6a647', rough=0.12, metal=1.0)
    for side in (1, -1):
        wire_arm(parts, side, (side * 0.05, 0.50, 0.0), vin, ball)
        wire_leg(parts, side, (side * 0.045, 0.30, 0.0), vin)
    shoes(parts)

def gem_path(L, W, wire, y0=0.0):
    """planar Gem paper clip centreline in (x, y): length L (y0..y0+L), width W (outer). Three bends: big bottom U, medium top U,
    small inner bottom U; the classic shape."""
    w0 = W / 2 - wire; pts = []
    xb_c, rb = 0.012 * W / 0.18, w0 * 0.93                     # big bottom U
    xo_l, xo_r = xb_c - rb, xb_c + rb
    rm = (xo_r - (-0.0)) * 0.0 + rb * 0.78; xm_c = xo_l + rm      # medium top U (from the big U's left leg)
    xi_r = xm_c + rm; rs = rm * 0.62; xs_c = xi_r - rs           # small inner bottom U
    xi_l = xs_c - rs
    yb = y0 + rb + wire; yt = y0 + L - rm - wire; ys = y0 + L * 0.22 + rs
    def arc(cx, cy, r, a0, a1, n=20): return [Vector((cx + r * math.cos(a0 + (a1 - a0) * k / n), cy + r * math.sin(a0 + (a1 - a0) * k / n), 0)) for k in range(n + 1)]
    pts += [Vector((xi_l, y0 + L * 0.62, 0))]                    # inner end
    pts += arc(xs_c, ys, rs, math.pi, 2 * math.pi)               # down the inner leg, small U
    pts += [Vector((xi_r, yt, 0))]
    pts += arc(xm_c, yt, rm, 0, math.pi)                          # medium top U
    pts += [Vector((xo_l, yb, 0))]
    pts += arc(xb_c, yb, rb, math.pi, 2 * math.pi)               # big bottom U
    pts += [Vector((xo_r, y0 + L * 0.80, 0))]                    # outer end
    return pts
def place(pts, origin, ex, ey, ez=(0, 0, 1), skew=None):
    O, X, Y, Z = Vector(origin), Vector(ex), Vector(ey), Vector(ez)
    out = []
    for p in pts:
        q = O + X * p.x + Y * p.y + Z * p.z
        if skew: q = q + Vector(skew[0]) * (skew[1](p))
        out.append(q)
    return out

def build_link(parts):
    steel_state = STATE == 'drawer'
    green = M('link_vinyl', '#3fa535', rough=0.26, spec=0.55) if not steel_state else M('link_steel', '#c7c9cd', rough=0.25, metal=1.0)
    wire = 0.022; Lc, Wc = 0.64, 0.19
    pts = place(gem_path(Lc, Wc, wire), (0, 0.285, 0), (1, 0, 0), (0, 1, 0))
    bm = bmesh.new(); tube_bm(bm, pts, wire, sides=16, step=0.008)
    parts.append((new_obj('clip_body', bm, [green]), rigid('Spine2'), 'body'))
    for side in (1, -1): googly(parts, side, (side * 0.056, EYE_Y, wire + 0.002), (side * 0.08, 0, 1), 0.052, pupils(side))
    mouth(parts, (0.005, 0.638, wire + 0.004), (0, 0, 1), 0.040)
    vin = green; ball = green if not steel_state else M('mappin_green', '#3fa535', rough=0.2)
    if not steel_state: ball = M('mappin_green', '#2f8f28', rough=0.12, spec=0.7)
    # side wires of the clip at y = 0.5: left (+X) ~ +0.083, right ~ -0.06
    for side, ax in ((1, 0.083), (-1, -0.062)):
        wire_arm(parts, side, (ax, 0.50, 0.0), vin, ball, exit_pt=(side * 0.11, 0.497, 0.0))
        wire_leg(parts, side, (side * 0.045, 0.300, 0.0), vin)
    shoes(parts)
    if steel_state:
        # overflow: extra plain steel clips hooked on and tangled round its own legs
        st = M('steel_clip', '#c3c5ca', rough=0.3, metal=1.0, dust=False)
        small = gem_path(0.17, 0.052, 0.0065)
        specs = [  # (name, origin, ex, ey, weight)
            ('fault_clip_hook_0', (0.035, 0.335, 0.0), (0.25, -0.25, 0.94), (0.30, -0.93, -0.18), rigid('Spine2')),
            ('fault_clip_hook_1', (-0.03, 0.305, 0.01), (-0.9, -0.1, 0.4), (-0.25, -0.95, 0.15), rigid('Spine2')),
            ('fault_clip_shinL', (0.10, 0.20, -0.03), (0.0, 0.25, 0.97), (-0.97, 0.15, 0.0), rigid('LeftLeg')),
            ('fault_clip_shinR', (-0.05, 0.15, 0.03), (0.2, 0.3, -0.93), (0.95, 0.1, 0.2), rigid('RightLeg')),
            ('fault_clip_ankleL', (0.035, 0.085, 0.04), (0.9, 0.35, 0.2), (-0.1, 0.25, -0.96), rigid('LeftLeg')),
        ]
        for nm, o, ex, ey, wf in specs:
            X = Vector(ex).normalized(); Y = Vector(ey); Y = (Y - X * Y.dot(X)).normalized(); Z = X.cross(Y)
            # centre the small clip on its origin
            cp = [p - Vector((0, 0.085, 0)) for p in small]
            bm = bmesh.new(); tube_bm(bm, place(cp, o, X, Y, Z), 0.0065, sides=10, step=0.005)
            parts.append((new_obj(nm, bm, [st]), wf, nm))
        # one long clip snagged across both shins (tangles the feet): halves follow each leg
        X = Vector((1, 0, 0)); Y = Vector((0, 0.2, 1)).normalized(); Z = X.cross(Y)
        cp = [Vector((p.y - 0.10, p.x, 0)) for p in gem_path(0.20, 0.06, 0.0065)]
        bm = bmesh.new(); tube_bm(bm, place(cp, (0, 0.12, 0.012), X, Y, Z), 0.0065, sides=10, step=0.005)
        parts.append((new_obj('fault_clip_tangle', bm, [st]), lambda p: {'LeftLeg': ss((p[0] + 0.05) / 0.10), 'RightLeg': 1 - ss((p[0] + 0.05) / 0.10)}, 'fault_clip_tangle'))

def build_bulb(parts):
    lit = STATE == 'friend'
    glass = M('bulb_glass', '#fff4dc', rough=0.02, alpha=0.30, spec=1.0, dust_col='#4a4844')     # drawer: dark, dusty, unlit
    brass = M('brass', '#d4a24c', rough=0.22, metal=1.0); sock = M('socket_green', '#2f6b2a', rough=0.35, spec=0.5)
    lamp = M('lamp', '#ffcf7a', rough=0.3, emit='#ffb44a', estr=40.0 if lit else 0.0)
    fil = M('filament_wire', '#9a9aa0', rough=0.3, metal=1.0)
    # green plastic socket (fairy-light string), ribbed
    sp = [(0.0, 0.268), (0.050, 0.268), (0.070, 0.276), (0.080, 0.292)]
    for k in range(6): y = 0.30 + 0.018 * k; sp += [(0.083, y), (0.086, y + 0.006), (0.083, y + 0.012)]
    sp += [(0.083, 0.414), (0.079, 0.420), (0.070, 0.420), (0.070, 0.405), (0.0, 0.405)]
    parts.append((lathe('socket', sp, [sock], seg=48), rigid('Spine2'), 'body'))
    # the bulb: brass screw base (threads), glass neck + globe, filament on two support wires, glow core
    bulb_parts = []
    bp = [(0.0, 0.392), (0.040, 0.392), (0.058, 0.398)]
    for k in range(7): y = 0.405 + 0.0135 * k; bp += [(0.064, y), (0.069, y + 0.0068)]
    bp += [(0.064, 0.500), (0.060, 0.505), (0.0, 0.505)]
    bulb_parts.append(lathe('bulb_base', bp, [brass], seg=48))
    gc, gr = 0.705, 0.192; gp = [(0.058, 0.500), (0.060, 0.520), (0.066, 0.540)]
    a_neck = math.asin((0.090) / gr)
    for k in range(0, 33):
        a = -math.pi / 2 + (math.pi - 0.0) * k / 32; r = gr * math.cos(a); y = gc + gr * math.sin(a)
        if y < 0.555: continue
        gp.append((max(r, 0.0), y))
    gp[-1] = (0.0, gc + gr)
    bulb_parts.append(lathe('bulb_glass', gp, [glass], seg=64, close=False))
    bm = bmesh.new()
    for x in (0.042, -0.042): tube_bm(bm, [(x * 0.5, 0.50, 0), (x, 0.62, 0), (x, 0.705, 0)], 0.0028, sides=8)
    tube_bm(bm, [(0, 0.50, 0), (0, 0.60, 0)], 0.010, sides=12)       # glass stem (clear-ish wire colour)
    bulb_parts.append(new_obj('filament_support', bm, [fil]))
    bm = bmesh.new(); pts = []
    for k in range(161):
        t = k / 160; x = -0.042 + 0.084 * t; a = 2 * math.pi * 11 * t; sag = -0.010 * math.sin(math.pi * t)
        pts.append(Vector((x, 0.708 + sag + 0.0065 * math.sin(a), 0.0065 * math.cos(a))))
    tube_bm(bm, pts, 0.0024, sides=6, step=0.002)
    bulb_parts.append(new_obj('filament', bm, [lamp]))
    if lit:
        bulb_parts.append(ellipsoid('glow', (0, 0.705, 0), (0.125, 0.115, 0.115), M('lamp_glow', '#ffd28a', rough=0.5, alpha=0.22, emit='#ffb44a', estr=3.0, ds=True), seg=32, ring=16))
    # eyes + mouth stuck on the glass
    face = []
    for side in (1, -1):
        y = EYE_Y; x = side * 0.056; z = math.sqrt(gr * gr - x * x - (y - gc) ** 2)
        n = Vector((x, y - gc, z)).normalized(); n2 = (n + Vector((0, 0, 1))).normalized()
        googly(face, side, Vector((x, y, z)) - n2 * 0.004, n2, 0.052, pupils(side))
    y = 0.64; z = math.sqrt(gr * gr - (y - gc) ** 2); mouth(face, (0, y, z + 0.001), (0, (y - gc), z), 0.042)
    if not lit:   # loose bulb: tilted and lifted in its socket (the whole bulb + its face move together)
        Rt = rotg((0, 0, 1), -13.0) @ rotg((1, 0, 0), 6.0); piv = (0.0, 0.42, 0.0)
        for ob in bulb_parts + [f[0] for f in face]:
            transform_obj(ob, Rt, piv); translate_obj(ob, (0.0, 0.014, 0.0))
    for ob in bulb_parts:
        grp = 'fault_loose_bulb' if not lit else 'body'
        parts.append((ob, rigid('Spine2'), grp))
    parts.extend(face)
    # tracing-paper wings -> Spring_Wing*1
    paper = M('tracing_paper', '#f4f1e8', rough=0.55, alpha=0.45, spec=0.3, ds=True)
    vein = M('tracing_vein', '#d9d2c2', rough=0.6, alpha=0.8, ds=True)
    for side in (1, -1):
        A = 'L' if side > 0 else 'R'; root = Vector((side * 0.045, 0.80, -0.150))
        ax_u = Vector((side * 0.55, 0.83, -0.12)).normalized(); ax_v = Vector((side * 0.10, 0.10, 1.0)).cross(ax_u).normalized()
        if not lit: ax_u = Vector((side * 0.75, 0.45, -0.30)).normalized(); ax_v = Vector((side * 0.10, 0.10, 1.0)).cross(ax_u).normalized()
        bm = bmesh.new(); NR, NT = 10, 40; VS = []
        ctr = root + ax_u * 0.17
        for i in range(NR + 1):
            row = []
            for j in range(NT):
                a = 2 * math.pi * j / NT; r = i / NR
                p = ctr + ax_u * (0.17 * r * math.cos(a)) + ax_v * (0.105 * r * math.sin(a))
                bend = (p - root).length; p = p + Vector((0, 0, -0.06 * bend * bend / 0.16))
                if not lit: p = p + Vector((0, -0.03 * math.sin(3 * a) * r, 0.02 * math.cos(5 * a) * r))
                row.append(bm.verts.new(G(*p)))
            VS.append(row)
        cv = bm.verts.new(G(*ctr))
        for i in range(NR):
            for j in range(NT):
                if i == 0: bm.faces.new((cv, VS[1][j], VS[1][(j + 1) % NT])); continue
                bm.faces.new((VS[i][j], VS[i][(j + 1) % NT], VS[i + 1][(j + 1) % NT], VS[i + 1][j]))
        # veins: a few raised threads from the root
        for k in range(5):
            a = math.radians(-60 + 30 * k); tip = ctr + ax_u * (0.16 * math.cos(a)) + ax_v * (0.097 * math.sin(a))
            pts = [root.lerp(tip, t) for t in (0.1, 0.5, 1.0)]
            pts = [p + Vector((0, 0, -0.06 * (p - root).length ** 2 / 0.16 + 0.002)) for p in pts]
            for f in tube_bm(bm, pts, 0.0022, sides=6, mid=1): pass
        ob = new_obj('wing_' + A, bm, [paper, vein], recalc=False)
        W1 = 'Spring_Wing%s1' % A
        parts.append((ob, (lambda rt: (lambda p: (lambda h: {'Spine2': 1 - ss((h - 0.01) / 0.10), W1: ss((h - 0.01) / 0.10)})((Vector(p) - rt).length)))(root), 'wing_' + A))
    # cable tail: twisted green pair out of the socket back -> Spring_Tail1/2; cut end (drawer: frayed copper)
    insul = M('cable_green', '#2f6b2a', rough=0.35)
    t1, t2, tt = Vector(BONES['Spring_Tail1'][0]), Vector(BONES['Spring_Tail2'][0]), Vector(BONES['Spring_Tail2'][1])
    path = [Vector((0, 0.33, -0.05)), t1, t2, tt]
    cc = tt + Vector((0, 0.06, -0.025))
    for k in range(1, 50):
        a = -math.pi / 2 - 2 * math.pi * 1.25 * k / 49; rr = 0.060 * (1 - 0.6 * k / 49)
        path.append(cc + Vector((0, rr * math.sin(a), rr * math.cos(a) * -1)))
    P = resample(chaikin(path[:4], 2) + path[4:], 0.004)
    bm = bmesh.new()
    for ph in (0.0, math.pi):
        tw = []; n = len(P)
        for i, p in enumerate(P):
            T = (P[min(i + 1, n - 1)] - P[max(i - 1, 0)]).normalized(); N = T.cross(Vector((1, 0, 0))).normalized(); B = T.cross(N)
            a = ph + i * 0.11; tw.append(p + (N * math.cos(a) + B * math.sin(a)) * 0.0085)
        tube_bm(bm, tw, 0.0082, sides=10, step=0.003)
    tail = new_obj('tail', bm, [insul])
    keys = [path[0], t1, t2, tt, cc]
    parts.append((tail, chain(keys, ['Spine2', 'Spring_Tail1', 'Spring_Tail2', 'Spring_Tail2'], [0.02, 0.05, 0.05], None), 'tail'))
    endp = P[-1]; endT = (P[-1] - P[-4]).normalized()
    if not lit:
        cu = M('copper', '#c8703a', rough=0.28, metal=1.0, dust=False); bm = bmesh.new(); rnd = random.Random(3)
        for k in range(14):
            d = (endT + Vector((rnd.uniform(-0.8, 0.8), rnd.uniform(-0.8, 0.8), rnd.uniform(-0.8, 0.8)))).normalized()
            p0 = endp + Vector((rnd.uniform(-0.008, 0.008), rnd.uniform(-0.008, 0.008), rnd.uniform(-0.008, 0.008)))
            p1 = p0 + endT * 0.010 + d * rnd.uniform(0.018, 0.034); p2 = p1 + d * 0.012 + Vector((0, -0.006, 0))
            tube_bm(bm, [p0, p1, p2], 0.0016, sides=5, step=0.004)
        parts.append((new_obj('fault_frayed_copper', bm, [cu]), rigid('Spring_Tail2'), 'fault_frayed_copper'))
    vin = M('bulb_wire', '#3d9a2e', rough=0.28); ball = M('mappin_green', '#2f8f28', rough=0.12, spec=0.7)
    for side in (1, -1):
        wire_arm(parts, side, (side * 0.050, 0.425, 0.0), vin, ball, exit_pt=(side * 0.112, 0.447, 0.0))
        wire_leg(parts, side, (side * 0.045, 0.285, 0.0), vin)
    shoes(parts)

BUILD = dict(pin=build_pin, clip=build_clip, nib=build_nib, link=build_link, bulb=build_bulb)
NOTES = {
    'pin': 'dome push-pin; rigid body Spine2; no neck; steel point out of the back. Fault (drawer): fault_dot_slid (a black dot one slot over), '
           'fault_dot_trail (the clean streak it left in the dust), fault_reinforcement_ring (white paper ring stuck crooked one slot off dot 1).',
    'clip': 'black binder clip on end; rigid body Spine2; handles = handle_L (Spring_AntennaL1/2) and handle_R (Spring_AntennaR1/2), '
            'base of each handle stays on Spine2 so the wire flexes like sprung steel. Fault: handles jammed crossed (27 deg each) + fault_rubber_band.',
    'nib': 'yellow hex pencil stub, point up (the head end), eraser down; rigid Spine2; wings = pencil shavings on Spring_Wing*1/2; antennae '
           'on Spring_Antenna*. Fault: no graphite point, splintered top (fault_splinters) + fault_lead_fragment stuck at an angle; wings limp + grey.',
    'link': 'lead Gem clip standing up, eyes + arms; rigid Spine2; followers = link_seg_*.glb. Drawer: plain steel + fault_clip_* (extra steel '
            'clips hooked on the bottom and round the shins; fault_clip_tangle spans both shins, halves on LeftLeg/RightLeg).',
    'bulb': 'fairy-light globe bulb in a green socket; rigid Spine2; wings (tracing paper) on Spring_Wing*1; cable tail on Spring_Tail1/2; '
            'material "lamp" (filament, emissive) + "lamp_glow" core + KHR point light LampLight on Spine2. Drawer: lamp emission 0, LampLight 0 W, '
            'the bulb is fault_loose_bulb (tilted 13 deg, lifted 14 mm in the socket), fault_frayed_copper at the cut cable end.',
}

# ------------------------------------------------------------------ assemble / export
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True); MATS.clear()
def export(path, light):
    bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', export_yup=True, export_apply=False, export_skins=True,
                              export_def_bones=False, export_animations=False, export_morph=True, export_lights=bool(light),
                              export_materials='EXPORT', use_selection=False, export_extras=True)
def assemble(parts, arm, sc):
    groups = {}
    for ob, wf, grp in parts:
        apply_weights(ob, wf); groups.setdefault(grp, []).append(ob)
    for ob, wf, grp in parts:
        a = ob.data.attributes.get('wire_s')
        if a is not None: ob.data.attributes.remove(a)
    final = []
    for grp, obs in groups.items():
        if len(obs) > 1:
            with bpy.context.temp_override(active_object=obs[0], selected_editable_objects=obs): bpy.ops.object.join()
        ob = obs[0]; ob.name = grp; ob.data.name = grp; final.append(ob)
    BB.bind(final, arm, sc)
    return final

def build_one(name, state, report):
    global STATE
    STATE = state; reset()
    cfg = CAST[name]; sc = cfg['height'] / BB.H0
    parts = []; BUILD[name](parts)
    arm = BB.build_armature(cfg['proxy'], sc)
    arm['stationery'] = json.dumps(dict(bug=name, state=state, proxy=cfg['proxy'], anims='bakeoff/act3_cast/anim/dbb_%s_*.glb' % cfg['proxy'],
                                        mute_rotation_bones=['Neck', 'Head'],
                                        note='rigid hero object on Spine2; drop Neck/Head rotation tracks so eyes/antennae/handles stay on the body'))
    objs = assemble(parts, arm, sc)
    light = None
    if name == 'bulb':
        ld = bpy.data.lights.new('LampLight', 'POINT'); ld.energy = 4.0 if state == 'friend' else 0.0; ld.color = (1.0, 0.72, 0.38); ld.shadow_soft_size = 0.03
        light = bpy.data.objects.new('LampLight', ld); bpy.context.scene.collection.objects.link(light)
        light.parent = arm; light.parent_type = 'BONE'; light.parent_bone = 'Spine2'
        bpy.context.view_layer.update(); light.matrix_world = Matrix.Translation(G(0, 0.705, 0) * sc)
    bpy.context.view_layer.update()
    fn = name + ('' if state == 'friend' else '_drawer') + '.glb'
    path = os.path.join(OUT, fn); export(path, light)
    if SAVE_BLEND: bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, 'out', fn.replace('.glb', '.blend')))
    dg = bpy.context.evaluated_depsgraph_get(); ys = []
    for ob in objs:
        e = ob.evaluated_get(dg); me = e.to_mesh(); ys += [(e.matrix_world @ v.co).z for v in me.vertices]; e.to_mesh_clear()
    report[fn] = dict(objects=sorted(o.name for o in objs), verts=sum(len(o.data.vertices) for o in objs), y=[round(min(ys), 4), round(max(ys), 4)],
                      materials=sorted(MATS.keys()), note=NOTES[name])
    print('[stationery] %s: %d verts, y %.3f..%.3f, objects %s' % (fn, report[fn]['verts'], min(ys), max(ys), report[fn]['objects']))

# follower link: one coloured clip link lying along the chain (YZ plane, skewed so neighbours never overlap), two wire legs + cap-eraser feet
SEG_T = {'Hips': ((0, 0.120, 0), (0, 0.200, 0), None), 'Spine': ((0, 0.200, 0), (0, 0.290, 0), 'Hips')}
for _s, _S in ((1, 'Left'), (-1, 'Right')):
    _x = _s * 0.055
    SEG_T[_S + 'UpLeg'] = ((_x, 0.090, 0), (_x, 0.060, 0.002), 'Hips'); SEG_T[_S + 'Leg'] = ((_x, 0.060, 0.002), (_x, 0.030, 0), _S + 'UpLeg')
    SEG_T[_S + 'Foot'] = ((_x, 0.030, 0), (_x, 0.012, 0.045), _S + 'Leg'); SEG_T[_S + 'ToeBase'] = ((_x, 0.012, 0.045), (_x, 0.012, 0.070), _S + 'Foot')
SEG_COLOURS = [('yellow', '#f4c20d'), ('orange', '#f2661c'), ('pink', '#e93d93'), ('purple', '#8b3fc6')]
def build_seg(tag, col, state, report):
    global STATE, BONES
    STATE = state; reset(); keep = BONES; BONES = dict(SEG_T)
    try:
        vin = M('link_vinyl', col, rough=0.26, spec=0.55) if state == 'friend' else M('link_steel', '#c7c9cd', rough=0.25, metal=1.0)
        parts = []; wire = 0.016
        cp = gem_path(0.36, 0.125, wire)                              # x across, y along -> map y onto +Z (chain axis), x onto Y (up)
        X = Vector((0, 1, 0)); Y = Vector((0, 0, 1)); Z = Vector((1, 0, 0))
        tw = 6.0 if state == 'drawer' else 0.0
        pts = []
        for p in cp:
            q = Vector((0, 0.300, -0.120)) + X * p.x + Y * p.y
            q.x += 0.026 * (p.y / 0.36)                                # skew: front hook end sits 2.6 cm to the side of the next link's tail
            pts.append(q)
        if tw: pts = [Vector((0, 0.30, 0.06)) + rotg((0, 0, 1), tw) @ (q - Vector((0, 0.30, 0.06))) for q in pts]
        bm = bmesh.new(); tube_bm(bm, pts, wire, sides=14, step=0.006)
        parts.append((new_obj('link', bm, [vin]), rigid('Hips'), 'body'))
        for side in (1, -1):
            S = 'Left' if side > 0 else 'Right'
            a = Vector((side * 0.004, 0.245, 0.0)); hp = Vector(SEG_T[S + 'UpLeg'][0]); kn = Vector(SEG_T[S + 'Leg'][0]); an = Vector(SEG_T[S + 'Foot'][0])
            end = an + Vector((0, -0.012, 0.004)); keys = [a, hp, kn, an, end]
            path = chaikin(keys, 3)
            parts.append((tube('leg_' + S, path, 0.0115, vin), chain(keys, ['Hips', S + 'UpLeg', S + 'Leg', S + 'Foot'], [0.06, 0.02, 0.012], path), 'body'))
        pink = M('cap_eraser', '#f07fa2', rough=0.82, spec=0.3); hole = M('cap_eraser_inner', '#b85570', rough=0.9, spec=0.2)
        for side in (1, -1):
            S = 'Left' if side > 0 else 'Right'; bm = bmesh.new()
            cap_eraser_bm(bm, side * 0.055 / 0.62, heel_z=-0.045, toe_z=0.115, scale=0.62)
            parts.append((new_obj('shoe_' + S, bm, [pink, hole], sharp=50), nearest([S + 'Foot', S + 'ToeBase'], 3.0), 'body'))
        arm = BB.build_armature('caterpillar_seg', 1.0, SEG_T)
        arm['stationery'] = json.dumps(dict(bug='link_seg', state=state, colour=tag, follows='link (caterpillar driver: lead rotations i beats late, 0.21 m behind)'))
        objs = assemble(parts, arm, 1.0)
        fn = 'link_seg_%s.glb' % tag; export(os.path.join(OUT, fn), None)
        report[fn] = dict(objects=sorted(o.name for o in objs), verts=sum(len(o.data.vertices) for o in objs), colour=col if state == 'friend' else 'steel')
        print('[stationery] %s' % fn)
    finally:
        BONES = keep

def main():
    rp = os.path.join(OUT, 'stationery.json')
    report = json.load(open(rp)).get('files', {}) if os.path.exists(rp) else {}
    for name in BUILD:
        if ONLY and name not in ONLY: continue
        for st in STATES: build_one(name, st, report)
    if not ONLY or 'link' in ONLY or 'link_seg' in ONLY:
        if 'friend' in STATES:
            for i, (tag, col) in enumerate(SEG_COLOURS): build_seg('%d' % (i + 1), col, 'friend', report)
        if 'drawer' in STATES: build_seg('drawer', '#c7c9cd', 'drawer', report)
    json.dump(dict(frame='glTF metres, +Y up, faces +Z, left = +X, soles y = 0, root node Armature; skeleton = proxy (build_bugs.py)',
                   cast={k: v for k, v in CAST.items()}, files=report), open(rp, 'w'), indent=1)
    print('[stationery] report ->', rp)

if __name__ == '__main__':
    main()

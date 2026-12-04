# Build the five bug DANCER proxies (+ the caterpillar follower segment) on ONE shared humanoid skeleton. Rerunnable.
#   flock /tmp/vibesong-gpu.lock /home/jade/opt/blender-4.5.17-linux-x64/blender -b --factory-startup \
#       --python bakeoff/common/bugs/build/build_bugs.py [-- --only ladybug,beetle] [--blend]
# Writes bakeoff/common/bugs/<bug>.glb, caterpillar_seg.glb, proportions.json (and <bug>.blend with --blend).
#
# Skeleton: hierarchy + finger layout from Quaternius "Universal Base Characters" (CC0, Superhero_Male_FullBody; UE names renamed to
# the Mixamo names our cast uses: pelvis->Hips, spine_01..03->Spine..Spine2, neck_01->Neck, clavicle->Shoulder, upperarm->Arm,
# lowerarm->ForeArm, hand->Hand, <finger>_01..03->Hand<Finger>1..3, thigh->UpLeg, calf->Leg, foot->Foot, ball->ToeBase,
# ball_leaf->Toe_End). Joint POSITIONS are re-proportioned to the locked bug numbers (docs/art_direction_half2_world.md 4.3);
# the donor is read live if present (bakeoff/common/bugs/_raw/ubc_dl/...) for the finger layout, else the cached table below.
# Extra bones: Left/RightEye, Spring_Antenna*, Spring_Wing*, Spring_Tail*, the lagged second arm pair (*Lag), HeadTop_End, Toe_End.
# Frame (glTF): metres, +Y up, faces +Z, left = +X, soles at y = 0. Blender: (x, y, z)_gltf = (x, z, -y)_blender.
import bpy, bmesh, json, math, os, sys
from mathutils import Vector, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(HERE)
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
ONLY = None
SAVE_BLEND = '--blend' in argv
if '--only' in argv: ONLY = argv[argv.index('--only') + 1].split(',')

H0 = 0.90                       # skeleton design height (sole -> crown)
def G(x, y, z): return Vector((x, -z, y))          # glTF -> Blender
def GL(v): return [round(v.x, 5), round(v.z, 5), round(-v.y, 5)]   # Blender -> glTF list

# ------------------------------------------------------------------ locked proportions (H = 0.90; glTF coords, LEFT side; right = mirror)
A45 = math.radians(45)
ARM_DIR = (math.cos(A45), -math.sin(A45), 0.0)     # A-pose, left arm
L_UP, L_FO, L_HAND = 0.105, 0.090, 0.100          # upper arm, forearm, mitten hand (wrist -> tip)
L_FOOT = 1.6 * L_HAND                               # 0.136: heel -> toe tip
J = {   # name: (x, y, z) of the joint (bone head)
    'Hips': (0, 0.290, 0), 'Spine': (0, 0.345, 0), 'Spine1': (0, 0.410, 0), 'Spine2': (0, 0.475, 0),
    'Neck': (0, 0.555, 0), 'Head': (0, 0.585, 0), 'HeadTop_End': (0, 0.900, 0),
    'LeftEye': (0.056, 0.735, 0.122),
    'Spring_AntennaL1': (0.050, 0.865, 0.010), 'Spring_AntennaL2': (0.078, 0.945, 0.020), 'Spring_AntennaL_tip': (0.100, 1.010, 0.040),
    'LeftShoulder': (0.030, 0.500, 0), 'LeftArm': (0.100, 0.500, 0),
    'Spring_WingL1': (0.030, 0.560, -0.100), 'Spring_WingL2': (0.055, 0.420, -0.135), 'Spring_WingL_tip': (0.070, 0.270, -0.150),
    'LeftShoulderLag': (0.030, 0.470, 0.010), 'LeftArmLag': (0.095, 0.465, 0.015),
    'Spring_Tail1': (0, 0.300, -0.070), 'Spring_Tail2': (0, 0.250, -0.170), 'Spring_Tail_tip': (0, 0.200, -0.250),
    'LeftUpLeg': (0.075, 0.270, 0), 'LeftLeg': (0.075, 0.145, 0.004), 'LeftFoot': (0.075, 0.040, -0.004),
    'LeftToeBase': (0.075, 0.014, 0.068), 'LeftToe_End': (0.075, 0.014, 0.118),
}
def add(a, b, s=1.0): return tuple(a[i] + s * b[i] for i in range(3))
J['LeftForeArm'] = add(J['LeftArm'], ARM_DIR, L_UP)
J['LeftHand'] = add(J['LeftForeArm'], ARM_DIR, L_FO)
J['LeftForeArmLag'] = add(J['LeftArmLag'], ARM_DIR, L_UP * 0.9)
J['LeftHandLag'] = add(J['LeftForeArmLag'], ARM_DIR, L_FO * 0.9)

# finger layout from the donor (hand space: u = along the arm, v = palm-up (T-pose +Y), w = forward (+Z)), scaled to L_HAND
DONOR_GLTF = os.path.join(OUT, '_raw/ubc_dl/x/Universal Base Characters[Standard]/Base Characters/Godot - UE/Superhero_Male_FullBody.gltf')
FINGER_CACHE = {  # donor (Superhero_Male, left hand, T-pose) joint - hand_l, metres; donor hand length (wrist -> middle tip) 0.214
    'thumb_01': (0.034, -0.027, 0.041), 'thumb_02': (0.065, -0.046, 0.056), 'thumb_03': (0.093, -0.063, 0.069), 'thumb_04_leaf': (0.121, -0.080, 0.082),
    'index_01': (0.118, -0.007, 0.040), 'index_02': (0.150, -0.008, 0.040), 'index_03': (0.178, -0.009, 0.039), 'index_04_leaf': (0.202, -0.010, 0.039),
    'middle_01': (0.116, -0.004, 0.015), 'middle_02': (0.153, -0.006, 0.014), 'middle_03': (0.184, -0.007, 0.013), 'middle_04_leaf': (0.214, -0.008, 0.013),
    'ring_01': (0.110, -0.004, -0.013), 'ring_02': (0.146, -0.006, -0.013), 'ring_03': (0.174, -0.007, -0.012), 'ring_04_leaf': (0.203, -0.008, -0.012),
    'pinky_01': (0.099, -0.006, -0.035), 'pinky_02': (0.131, -0.007, -0.036), 'pinky_03': (0.158, -0.008, -0.037), 'pinky_04_leaf': (0.180, -0.009, -0.038),
}
def donor_fingers():
    try:
        g = json.load(open(DONOR_GLTF)); N = g['nodes']; par = {}
        for i, n in enumerate(N):
            for c in n.get('children', []): par[c] = i
        def L(n):
            q = n.get('rotation', [0, 0, 0, 1]); M = Matrix.Translation(Vector(n.get('translation', [0, 0, 0])))
            from mathutils import Quaternion
            return M @ Quaternion((q[3], q[0], q[1], q[2])).to_matrix().to_4x4()
        W = {}
        def w(i):
            if i not in W: W[i] = L(N[i]) if i not in par else w(par[i]) @ L(N[i])
            return W[i]
        idx = {n['name']: i for i, n in enumerate(N)}
        h = w(idx['hand_l']).translation
        out = {}
        for k in FINGER_CACHE:
            p = w(idx[k + '_l']).translation - h; out[k] = (p.x, p.y, p.z)
        return out, 'donor gltf (live)'
    except Exception as e:
        return FINGER_CACHE, 'cached table (%s)' % type(e).__name__
FING, FING_SRC = donor_fingers()
DONOR_HAND = FING['middle_04_leaf'][0]
def hand_point(side, off):
    """donor hand-space offset -> glTF world point on our A-posed hand (side +1 left / -1 right)"""
    s = L_HAND / DONOR_HAND; u = Vector(ARM_DIR); v = Vector((math.sin(A45), math.cos(A45), 0)); w = Vector((0, 0, 1))
    h = Vector(J['LeftHand']); p = h + u * (off[0] * s) + v * (off[1] * s) + w * (off[2] * s * 1.15)
    return (side * p.x, p.y, p.z)
FMAP = {'Thumb': 'thumb', 'Index': 'index', 'Middle': 'middle', 'Ring': 'ring', 'Pinky': 'pinky'}

# full bone table: name -> (head glTF, tail glTF, parent); both sides
def mirror(n): return n.replace('Left', 'Right').replace('AntennaL', 'AntennaR').replace('WingL', 'WingR')
def P(name, side=1):
    x, y, z = J[name]; return (side * x, y, z)
BONES = {}
def bone(name, head, tail, parent): BONES[name] = (tuple(head), tuple(tail), parent)
bone('Hips', P('Hips'), P('Spine'), None)
bone('Spine', P('Spine'), P('Spine1'), 'Hips'); bone('Spine1', P('Spine1'), P('Spine2'), 'Spine')
bone('Spine2', P('Spine2'), P('Neck'), 'Spine1'); bone('Neck', P('Neck'), P('Head'), 'Spine2')
bone('Head', P('Head'), P('HeadTop_End'), 'Neck'); bone('HeadTop_End', P('HeadTop_End'), add(P('HeadTop_End'), (0, 0.04, 0)), 'Head')
bone('Spring_Tail1', P('Spring_Tail1'), P('Spring_Tail2'), 'Hips'); bone('Spring_Tail2', P('Spring_Tail2'), P('Spring_Tail_tip'), 'Spring_Tail1')
for side, S in ((1, 'Left'), (-1, 'Right')):
    nm = (lambda n: n) if side > 0 else mirror
    e = P('LeftEye', side); bone(nm('LeftEye'), e, add(e, (0, 0, 0.04)), 'Head')
    bone(nm('Spring_AntennaL1'), P('Spring_AntennaL1', side), P('Spring_AntennaL2', side), 'Head')
    bone(nm('Spring_AntennaL2'), P('Spring_AntennaL2', side), P('Spring_AntennaL_tip', side), nm('Spring_AntennaL1'))
    bone(nm('Spring_WingL1'), P('Spring_WingL1', side), P('Spring_WingL2', side), 'Spine2')
    bone(nm('Spring_WingL2'), P('Spring_WingL2', side), P('Spring_WingL_tip', side), nm('Spring_WingL1'))
    bone(S + 'Shoulder', P('LeftShoulder', side), P('LeftArm', side), 'Spine2')
    bone(S + 'Arm', P('LeftArm', side), P('LeftForeArm', side), S + 'Shoulder')
    bone(S + 'ForeArm', P('LeftForeArm', side), P('LeftHand', side), S + 'Arm')
    bone(S + 'Hand', P('LeftHand', side), hand_point(side, FING['middle_01']), S + 'ForeArm')
    for F, f in FMAP.items():
        pts = [hand_point(side, FING['%s_0%d' % (f, k)]) for k in (1, 2, 3)] + [hand_point(side, FING[f + '_04_leaf'])]
        for k in range(3):
            bone('%sHand%s%d' % (S, F, k + 1), pts[k], pts[k + 1], S + 'Hand' if k == 0 else '%sHand%s%d' % (S, F, k))
    bone(S + 'ShoulderLag', P('LeftShoulderLag', side), P('LeftArmLag', side), 'Spine2')
    bone(S + 'ArmLag', P('LeftArmLag', side), P('LeftForeArmLag', side), S + 'ShoulderLag')
    bone(S + 'ForeArmLag', P('LeftForeArmLag', side), P('LeftHandLag', side), S + 'ArmLag')
    hl = P('LeftHandLag', side); bone(S + 'HandLag', hl, add(hl, (side * L_HAND * 0.6 * ARM_DIR[0], L_HAND * 0.6 * ARM_DIR[1], 0)), S + 'ForeArmLag')
    bone(S + 'UpLeg', P('LeftUpLeg', side), P('LeftLeg', side), 'Hips')
    bone(S + 'Leg', P('LeftLeg', side), P('LeftFoot', side), S + 'UpLeg')
    bone(S + 'Foot', P('LeftFoot', side), P('LeftToeBase', side), S + 'Leg')
    bone(S + 'ToeBase', P('LeftToeBase', side), P('LeftToe_End', side), S + 'Foot')
    te = P('LeftToe_End', side); bone(S + 'Toe_End', te, add(te, (0, 0, 0.02)), S + 'ToeBase')

# ------------------------------------------------------------------ palette (sprite canon assets/concepts/half2_r1/bugs_d1_sprite_canon.png)
def hexc(h): h = h.lstrip('#'); return tuple(((int(h[i:i + 2], 16) / 255.0) ** 2.2) for i in (0, 2, 4)) + (1.0,)
PAL = {
    'body': '#2b2836', 'cream': '#f0dcb4', 'eye': '#0d0b10', 'white': '#ffffff',
    'red': '#d8261f', 'teal': '#0f5a63', 'teal2': '#1c7d86', 'rose': '#c48a92', 'rose2': '#e2b3b6', 'rose3': '#9a5f6a',
    'green': '#6a9e2e', 'green2': '#86b843', 'orange': '#ee7d1e', 'ink': '#1d2b66', 'ink2': '#2c3d85', 'yellow': '#ffd83a',
    'wingblue': '#9cc8f0', 'horn': '#123f47',
}
MATS = {}
def mat(name, col, rough=0.28, emit=None, estr=0.0, spec=0.6):
    key = name
    if key in MATS: return MATS[key]
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = hexc(col); b.inputs['Roughness'].default_value = rough
    b.inputs['Specular IOR Level'].default_value = spec
    if emit:
        b.inputs['Emission Color'].default_value = hexc(emit); b.inputs['Emission Strength'].default_value = estr
    m.diffuse_color = hexc(col)
    MATS[key] = m; return m

# ------------------------------------------------------------------ primitives (glTF coords in, Blender meshes out)
def _obj(name, bm, material):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob)
    me.materials.append(material); return ob
def ellipsoid(name, c, r, material, seg=40, ring=24, rot=None, cut=None):
    """r = (rx, ry, rz) glTF radii; rot = (axis 'x'|'y'|'z', deg) glTF rotation; cut = list of (point, normal) glTF planes, keeps the side
    the normal points AWAY from (clear_outer)."""
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=ring, radius=1.0)
    M = Matrix.Diagonal((r[0], r[2], r[1], 1.0))          # glTF (rx, ry, rz) -> Blender (x, y=-z, z=y) radii
    if rot:
        ax = {'x': Vector((1, 0, 0)), 'y': Vector((0, 0, 1)), 'z': Vector((0, -1, 0))}[rot[0]]
        M = Matrix.Rotation(math.radians(rot[1]), 4, ax) @ M
    bmesh.ops.transform(bm, matrix=Matrix.Translation(G(*c)) @ M, verts=bm.verts)
    for (pt, nrm) in (cut or []):
        geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
        bmesh.ops.bisect_plane(bm, geom=geom, plane_co=G(*pt), plane_no=G(*nrm), clear_outer=True)
        edges = [e for e in bm.edges if e.is_boundary]
        if edges: bmesh.ops.holes_fill(bm, edges=edges)
    return _obj(name, bm, material)
def capsule(name, p0, p1, r0, material, r1=None, seg=28, ring=16):
    """capsule from p0 to p1 (glTF), radius r0 (-> r1 tapered)"""
    r1 = r0 if r1 is None else r1
    a, b = G(*p0), G(*p1); d = b - a; L = d.length
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=ring, radius=1.0)
    for v in bm.verts:
        top = v.co.z >= 0; rr = r1 if top else r0
        v.co = Vector((v.co.x * rr, v.co.y * rr, v.co.z * rr + (L if top else 0.0)))
    q = Vector((0, 0, 1)).rotation_difference(d.normalized())
    bmesh.ops.transform(bm, matrix=Matrix.Translation(a) @ q.to_matrix().to_4x4(), verts=bm.verts)
    return _obj(name, bm, material)
def cone(name, p0, p1, r, material, seg=24):
    a, b = G(*p0), G(*p1); d = b - a
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r * 0.12, depth=d.length)
    bmesh.ops.translate(bm, vec=Vector((0, 0, d.length / 2)), verts=bm.verts)
    q = Vector((0, 0, 1)).rotation_difference(d.normalized())
    bmesh.ops.transform(bm, matrix=Matrix.Translation(a) @ q.to_matrix().to_4x4(), verts=bm.verts)
    return _obj(name, bm, material)
def lid(name, c, r, material, seg=32, ring=12):
    """eyelid shell around an eye: a cap about +Y of radius r; basis = folded to a 12 deg crown cap, shape keys blink (105 deg, closed)
    and squint (70 deg)."""
    bm = bmesh.new(); verts = []
    def P(th, ph):
        return Vector((r * math.sin(th) * math.cos(ph), r * math.sin(th) * math.sin(ph), r * math.cos(th)))  # local: polar axis = +Z(blender up)
    top = bm.verts.new(Vector((0, 0, r)))
    for k in range(1, ring + 1):
        row = [bm.verts.new(P(math.radians(12) * k / ring, 2 * math.pi * j / seg)) for j in range(seg)]; verts.append(row)
    for j in range(seg): bm.faces.new((top, verts[0][j], verts[0][(j + 1) % seg]))
    for k in range(ring - 1):
        for j in range(seg): bm.faces.new((verts[k][j], verts[k + 1][j], verts[k + 1][(j + 1) % seg], verts[k][(j + 1) % seg]))
    bm.normal_update()
    bmesh.ops.translate(bm, vec=G(*c), verts=bm.verts)
    ob = _obj(name, bm, material)
    ob.shape_key_add(name='Basis')
    for key, deg in (('blink', 108), ('squint', 72)):
        sk = ob.shape_key_add(name=key); i = 1
        for k in range(ring):
            for j in range(seg):
                sk.data[i].co = P(math.radians(deg) * (k + 1) / ring, 2 * math.pi * j / seg) + G(*c); i += 1
    return ob
def flat_disc(name, c, nrm, r, material, th=0.004):
    """a thin lens (spot / highlight) centred at c, facing nrm (glTF)"""
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=20, v_segments=10, radius=1.0)
    bmesh.ops.scale(bm, vec=Vector((r, r, th)), verts=bm.verts)
    q = Vector((0, 0, 1)).rotation_difference(G(*nrm).normalized())
    bmesh.ops.transform(bm, matrix=Matrix.Translation(G(*c)) @ q.to_matrix().to_4x4(), verts=bm.verts)
    return _obj(name, bm, material)

def on_ellipsoid(c, r, d):
    """point on ellipsoid (c, r) in direction d (glTF), + the outward normal"""
    d = Vector(d).normalized(); k = 1.0 / math.sqrt(sum((d[i] / r[i]) ** 2 for i in range(3)))
    p = Vector(c) + d * k; n = Vector((d[0] / r[0] ** 2, d[1] / r[1] ** 2, d[2] / r[2] ** 2)).normalized()
    return tuple(p), tuple(n)

# ------------------------------------------------------------------ skinning helpers
def seg_dist(p, a, b):
    ab = b - a; t = max(0.0, min(1.0, (p - a).dot(ab) / max(ab.length_squared, 1e-12))); return (p - (a + ab * t)).length
def skin(ob, bones, power=6.0, scale=1.0):
    """weights by inverse distance to the bone segments (only the listed bones); one bone = rigid"""
    segs = {bn: (G(*BONES[bn][0]) * scale, G(*BONES[bn][1]) * scale) for bn in bones}
    vg = {bn: ob.vertex_groups.get(bn) or ob.vertex_groups.new(name=bn) for bn in bones}
    for v in ob.data.vertices:
        if len(bones) == 1: vg[bones[0]].add([v.index], 1.0, 'REPLACE'); continue
        ws = {bn: 1.0 / (seg_dist(v.co, *segs[bn]) + 0.01) ** power for bn in bones}
        tot = sum(ws.values()); ws = sorted(ws.items(), key=lambda kv: -kv[1])[:4]; tot = sum(w for _, w in ws)
        for bn, w in ws:
            if w / tot > 0.01: vg[bn].add([v.index], w / tot, 'REPLACE')

# ------------------------------------------------------------------ armature
def build_armature(name, scale, table=None):
    table = table or BONES
    arm = bpy.data.armatures.new(name); ob = bpy.data.objects.new('Armature', arm); bpy.context.scene.collection.objects.link(ob)
    bpy.context.view_layer.objects.active = ob; bpy.ops.object.mode_set(mode='EDIT')
    eb = {}
    for bn, (h, t, par) in table.items():
        b = arm.edit_bones.new(bn); b.head = G(*h) * scale; b.tail = G(*t) * scale
        if (b.tail - b.head).length < 1e-4: b.tail = b.head + Vector((0, 0, 0.02 * scale))
        b.align_roll(Vector((0, -1, 0)) if abs((b.tail - b.head).normalized().y) < 0.9 else Vector((0, 0, 1)))
        b.use_deform = True; eb[bn] = b
    for bn, (h, t, par) in table.items():
        if par: eb[bn].parent = eb[par]
    bpy.ops.object.mode_set(mode='OBJECT')
    return ob

def bind(objs, arm, scale):
    for ob in objs:
        if scale != 1.0:
            ob.data.transform(Matrix.Scale(scale, 4))
        ob.parent = arm; md = ob.modifiers.new('Armature', 'ARMATURE'); md.object = arm

# ------------------------------------------------------------------ shared body build (parts per bug via style dict)
def build_bug(bug):
    S = STYLE[bug]
    body = mat(bug + '_body', S['body'], rough=0.32)
    accent = mat(bug + '_accent', S['accent'], rough=0.18)
    cream = mat('cream', PAL['cream'], rough=0.4)
    eye = mat('eye_gloss', PAL['eye'], rough=0.04, spec=1.0)
    white = mat('eye_highlight', PAL['white'], rough=0.2, emit=PAL['white'], estr=1.5)
    tipm = mat(bug + '_tip', S['tip'], rough=0.25, emit=S['tip'], estr=0.6)
    parts = []   # (object, bones, power)
    def part(ob, bones, power=6.0): parts.append((ob, bones, power)); return ob
    slim = S.get('slim', 1.0)
    # head (one big rounded mass with the thorax): dark cap + cream face lens
    HC, HR = (0, 0.735, 0.0), (0.170, 0.165, 0.155)
    part(ellipsoid('head', HC, HR, mat(bug + '_head', S.get('head', S['body']), rough=0.3)), ['Head'])
    FC, FR = (0, 0.716, 0.040), (0.150, 0.130, 0.128)
    part(ellipsoid('face', FC, FR, cream), ['Head'])
    # thorax fused under the head, abdomen / pelvis below
    part(ellipsoid('thorax', (0, 0.535, 0.0), (0.118 * slim, 0.090, 0.100 * slim), mat(bug + '_thorax', S.get('thorax', S['body']))), ['Spine1', 'Spine2', 'Neck'], 4)
    part(ellipsoid('abdomen', (0, 0.390, 0.0), (0.112 * slim, 0.135, 0.098 * slim), mat(bug + '_abd', S.get('abd', S['body']))), ['Hips', 'Spine', 'Spine1'], 4)
    if S.get('belly'):
        part(ellipsoid('belly', (0, 0.405, 0.040 * slim), (0.080 * slim, 0.110, 0.070 * slim), mat(bug + '_belly', S['belly'], rough=0.4)), ['Hips', 'Spine', 'Spine1'], 4)
    # eyes (separate meshes on the eye bones) + lids
    for side, E in ((1, 'LeftEye'), (-1, 'RightEye')):
        ec = (side * 0.056, 0.735, 0.122)
        er = (0.046, 0.058, 0.046)
        e = ellipsoid('eye_' + ('L' if side > 0 else 'R'), ec, er, eye, seg=32, ring=20)
        hp, hn = on_ellipsoid(ec, er, (side * 0.30, 0.55, 0.78))
        hl = flat_disc('eyehl_' + ('L' if side > 0 else 'R'), hp, hn, 0.0115, white, th=0.003)
        e.data.materials.append(white)
        bpy.context.view_layer.objects.active = e
        hl.select_set(True); e.select_set(True)
        with bpy.context.temp_override(active_object=e, selected_editable_objects=[e, hl]): bpy.ops.object.join()
        e.select_set(False)
        part(e, [E])
        part(lid('lid_' + ('L' if side > 0 else 'R'), ec, 0.0485 * 1.22, mat(bug + '_head', S.get('head', S['body']))), ['Head'])
    # antennae
    for side, A in ((1, 'L'), (-1, 'R')):
        a1 = 'Spring_Antenna%s1' % A; a2 = 'Spring_Antenna%s2' % A
        p1, p2 = BONES[a1][0], BONES[a2][0]; p3 = BONES[a2][1]
        part(capsule('ant1' + A, p1, p2, 0.0095, body), [a1]); part(capsule('ant2' + A, p2, p3, 0.0085, body), [a2])
        if S.get('feather'):
            part(ellipsoid('feather' + A, add(p3, (side * 0.010, 0.020, 0)), (0.030, 0.065, 0.010), mat(bug + '_feather', S['feather'], rough=0.6),
                           rot=('z', -side * 22)), [a2])
        else:
            part(ellipsoid('anttip' + A, p3, (0.024, 0.024, 0.024), tipm), [a2])
    # arms: tubes + joint balls + mitten hands
    limb = mat(bug + '_limb', S.get('limb', S['body']), rough=0.32)
    for side, Sd in ((1, 'Left'), (-1, 'Right')):
        sh, el, wr = BONES[Sd + 'Arm'][0], BONES[Sd + 'ForeArm'][0], BONES[Sd + 'Hand'][0]
        part(ellipsoid('shoulder' + Sd, sh, (0.044, 0.044, 0.044), limb), [Sd + 'Arm'])
        part(capsule('uparm' + Sd, sh, el, 0.037, limb, 0.033), [Sd + 'Arm'])
        part(capsule('forearm' + Sd, el, wr, 0.033, limb, 0.031), [Sd + 'ForeArm'])
        u = Vector((side * ARM_DIR[0], ARM_DIR[1], 0)); hc = tuple(Vector(wr) + u * (L_HAND * 0.52))
        part(ellipsoid('mitt' + Sd, hc, (0.056, 0.042, 0.037), limb, rot=('z', side * -45 + (0 if side > 0 else 0))), [Sd + 'Hand'])
        tb = BONES[Sd + 'HandThumb2'][0]
        part(ellipsoid('thumb' + Sd, tb, (0.021, 0.021, 0.024), limb), [Sd + 'Hand'])
        # legs: thick short tubes, knee ball, big rounded shoe-like foot
        hp_, kn, an = BONES[Sd + 'UpLeg'][0], BONES[Sd + 'Leg'][0], BONES[Sd + 'Foot'][0]
        part(capsule('thigh' + Sd, hp_, kn, 0.056, limb, 0.050), [Sd + 'UpLeg'])
        part(capsule('shin' + Sd, kn, an, 0.050, limb, 0.038), [Sd + 'Leg'])
        heel_z, toe_z = -0.042, -0.042 + L_FOOT
        fc = (side * 0.077, 0.036, (heel_z + toe_z) / 2)
        part(ellipsoid('foot' + Sd, fc, (0.064, 0.046, L_FOOT / 2), mat(bug + '_foot', S.get('foot', S.get('limb', S['body'])), rough=0.3),
                       cut=[((0, 0.0005, 0), (0, -1, 0))]), [Sd + 'Foot', Sd + 'ToeBase'], 3)
    # per-bug signature parts
    S['extra'](part, mats=dict(body=body, accent=accent, cream=cream, tip=tipm, limb=limb))
    return parts

# signature parts ---------------------------------------------------------------------------------------------------------------
def shell_halves(part, m, c, r, spots=None, spotm=None, wing_bones=('Spring_WingL1', 'Spring_WingR1')):
    for side, wb in ((1, wing_bones[0]), (-1, wing_bones[1])):
        cut = [((0, 0, -0.035), (0, 0, 1)),                   # keep the back half (z < -0.035)
               ((side * 0.004, 0, 0), (-side, 0, 0))]         # keep this side (small split gap)
        part(ellipsoid('shell' + ('L' if side > 0 else 'R'), c, r, m, seg=48, ring=28, cut=cut), [wb])
        for i, d in enumerate(spots or []):
            dd = (side * d[0], d[1], d[2]); p, n = on_ellipsoid(c, r, dd)
            part(flat_disc('spot%s%d' % ('L' if side > 0 else 'R', i), p, n, d[3], spotm, th=0.006), [wb])
def x_ladybug(part, mats):
    blk = mat('ladybug_spot', PAL['body'], rough=0.25)
    shell_halves(part, mats['accent'], (0, 0.44, -0.070), (0.205, 0.225, 0.150),
                 spots=[(0.55, 0.45, -0.70, 0.030), (0.75, -0.15, -0.65, 0.033), (0.35, -0.55, -0.75, 0.028), (0.30, 0.05, -0.95, 0.026)], spotm=blk)
def x_beetle(part, mats):
    shell_halves(part, mats['accent'], (0, 0.45, -0.085), (0.200, 0.235, 0.150))
    part(cone('horn', (0, 0.83, 0.090), (0, 0.98, 0.165), 0.045, mat('beetle_horn', PAL['horn'], rough=0.15)), ['Head'])
    part(ellipsoid('chestplate', (0, 0.505, 0.048), (0.118, 0.085, 0.072), mats['accent']), ['Spine1', 'Spine2'], 4)
    for side, Sd in ((1, 'Left'), (-1, 'Right')):   # wide shoulders: shell pauldrons
        part(ellipsoid('pauldron' + Sd, add(BONES[Sd + 'Arm'][0], (side * 0.004, 0.018, 0)), (0.055, 0.040, 0.052), mats['accent']), [Sd + 'Arm'])
def x_moth(part, mats):
    fl = mat('moth_collar', PAL['rose2'], rough=0.7)
    for k in range(12):   # fluffy collar ring
        a = 2 * math.pi * k / 12; p = (0.118 * math.sin(a), 0.585 + 0.012 * math.cos(3 * a), 0.105 * math.cos(a))
        part(ellipsoid('collar%d' % k, p, (0.040, 0.034, 0.040), fl, seg=20, ring=12), ['Neck', 'Spine2'], 4)
    wing = mats['accent']; pat = mat('moth_wing_pattern', PAL['rose3'], rough=0.6)
    for side, A in ((1, 'L'), (-1, 'R')):  # wings hanging as a cape (two spring bones each)
        c = (side * 0.105, 0.400, -0.120)
        w = part(ellipsoid('wing' + A, c, (0.130, 0.220, 0.020), wing, rot=('z', side * 12), seg=36, ring=24),
                 ['Spring_Wing%s1' % A, 'Spring_Wing%s2' % A], 5)
        for i, (dy, rr) in enumerate(((0.06, 0.040), (-0.07, 0.050))):
            part(flat_disc('wingspot%s%d' % (A, i), (c[0] + side * 0.02, c[1] + dy, c[2] - 0.021), (0, 0, -1), rr, pat, th=0.003),
                 ['Spring_Wing%s1' % A, 'Spring_Wing%s2' % A], 5)
def x_caterpillar(part, mats):
    spot = mat('cat_spot', PAL['orange'], rough=0.3)
    for i, (d, rr) in enumerate((((0.6, 0.3, 0.75), 0.022), ((-0.6, 0.3, 0.75), 0.022), ((0.85, -0.2, 0.4), 0.020), ((-0.85, -0.2, 0.4), 0.020),
                                  ((0.5, 0.2, -0.85), 0.024), ((-0.5, 0.2, -0.85), 0.024))):
        p, n = on_ellipsoid((0, 0.390, 0.0), (0.112, 0.135, 0.098), d)
        part(flat_disc('cspot%d' % i, p, n, rr, spot, th=0.006), ['Hips', 'Spine', 'Spine1'], 4)
    # rear stub that the first follower tucks onto
    part(ellipsoid('rear', (0, 0.310, -0.080), (0.090, 0.085, 0.080), mats['body']), ['Hips'])
def x_firefly(part, mats):
    lampm = mat('lamp', PAL['yellow'], rough=0.3, emit=PAL['yellow'], estr=6.0)
    part(capsule('tail', BONES['Spring_Tail1'][0], BONES['Spring_Tail2'][0], 0.050, mats['body'], 0.058), ['Spring_Tail1'])
    part(ellipsoid('lampball', add(BONES['Spring_Tail2'][0], (0, -0.030, -0.045)), (0.074, 0.070, 0.088), lampm), ['Spring_Tail2'])
    wm = mat('firefly_wing', PAL['wingblue'], rough=0.15)
    for side, A in ((1, 'L'), (-1, 'R')):
        c = (side * 0.120, 0.600, -0.120)
        part(ellipsoid('wing' + A, c, (0.140, 0.070, 0.012), wm, rot=('z', side * 28), seg=32, ring=16), ['Spring_Wing%s1' % A])
        part(ellipsoid('wingb' + A, add(c, (side * -0.020, -0.060, 0.005)), (0.075, 0.040, 0.010), wm, rot=('z', side * -10), seg=32, ring=16),
             ['Spring_Wing%s1' % A])

STYLE = {
    'ladybug': dict(height=0.70, body=PAL['body'], accent=PAL['red'], tip=PAL['red'], extra=x_ladybug, belly=PAL['cream']),
    'beetle': dict(height=0.90, body=PAL['body'], accent=PAL['teal'], tip=PAL['teal2'], extra=x_beetle),
    'moth': dict(height=0.90, body=PAL['body'], accent=PAL['rose'], tip=PAL['rose'], feather=PAL['rose3'], extra=x_moth, slim=0.95),
    'caterpillar': dict(height=0.90, body=PAL['green'], head=PAL['green2'], thorax=PAL['green'], abd=PAL['green'], belly=PAL['cream'],
                        limb=PAL['body'], foot=PAL['body'], accent=PAL['green'], tip=PAL['orange'], extra=x_caterpillar),
    'firefly': dict(height=0.90, body=PAL['ink'], head=PAL['ink'], accent=PAL['ink2'], tip=PAL['yellow'], extra=x_firefly, slim=0.82),
}

# ------------------------------------------------------------------ export
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True); MATS.clear()
def export(path, extra_light=None):
    bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', export_yup=True, export_apply=False, export_skins=True,
                              export_def_bones=False, export_animations=False, export_morph=True, export_lights=bool(extra_light),
                              export_materials='EXPORT', use_selection=False)
def measure(objs, scale):
    """measured world bbox ranges (glTF y) of the head+thorax mass etc."""
    dg = bpy.context.evaluated_depsgraph_get(); out = {}
    for ob in objs:
        e = ob.evaluated_get(dg); me = e.to_mesh(); zs = [(e.matrix_world @ v.co) for v in me.vertices]; e.to_mesh_clear()
        out[ob.name] = [min(v.z for v in zs), max(v.z for v in zs), min(-v.y for v in zs), max(-v.y for v in zs), max(abs(v.x) for v in zs)]
    return out

def build_one(bug, props):
    reset()
    S = STYLE[bug]; sc = S['height'] / H0
    parts = build_bug(bug)
    arm = build_armature(bug, sc)
    objs = []
    for ob, bones, pw in parts:
        skin(ob, bones, pw)
        objs.append(ob)
    # join everything except the eyes and lids (separate meshes) into one body mesh
    keep = [o for o in objs if o.name.startswith(('eye_', 'lid_'))]
    rest = [o for o in objs if o not in keep]
    with bpy.context.temp_override(active_object=rest[0], selected_editable_objects=rest): bpy.ops.object.join()
    bodyob = rest[0]; bodyob.name = 'body'; bodyob.data.name = bug + '_body'
    bind([bodyob] + keep, arm, sc)
    light = None
    if bug == 'firefly':
        ld = bpy.data.lights.new('LampLight', 'POINT'); ld.energy = 3.0; ld.color = hexc(PAL['yellow'])[:3]; ld.shadow_soft_size = 0.05
        light = bpy.data.objects.new('LampLight', ld); bpy.context.scene.collection.objects.link(light)
        light.parent = arm; light.parent_type = 'BONE'; light.parent_bone = 'Spring_Tail2'
        tip = G(*BONES['Spring_Tail2'][0]) * sc + Vector((0, 0.045, -0.030)) * sc
        light.matrix_world = Matrix.Translation(tip)
    bpy.context.view_layer.update()
    m = measure([bodyob] + keep, sc)
    path = os.path.join(OUT, bug + '.glb'); export(path, light)
    if SAVE_BLEND: bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, 'build', bug + '.blend'))
    joints = {bn: [round(c * sc, 5) for c in BONES[bn][0]] for bn in BONES}
    by = m['body']; H = by[1]
    # proportions check
    hd = {k: v for k, v in m.items()}
    props[bug] = dict(height_m=round(S['height'], 4), scale_vs_shared=round(sc, 5), mesh_bbox_y=[round(by[0], 4), round(by[1], 4)],
                      joints_gltf=joints, verts=len(bodyob.data.vertices) + sum(len(o.data.vertices) for o in keep))
    print('[bugs] %s -> %s (verts %d, bbox y %.3f..%.3f)' % (bug, path, props[bug]['verts'], by[0], by[1]))

def build_segment(props):
    """caterpillar follower: ball + two little feet; mini skeleton with the lead's names"""
    reset()
    T = {'Hips': ((0, 0.120, 0), (0, 0.200, 0), None), 'Spine': ((0, 0.200, 0), (0, 0.290, 0), 'Hips')}
    for side, Sd in ((1, 'Left'), (-1, 'Right')):
        x = side * 0.055
        T[Sd + 'UpLeg'] = ((x, 0.090, 0), (x, 0.060, 0.002), 'Hips'); T[Sd + 'Leg'] = ((x, 0.060, 0.002), (x, 0.030, 0), Sd + 'UpLeg')
        T[Sd + 'Foot'] = ((x, 0.030, 0), (x, 0.012, 0.045), Sd + 'Leg'); T[Sd + 'ToeBase'] = ((x, 0.012, 0.045), (x, 0.012, 0.070), Sd + 'Foot')
    global BONES
    keepB = BONES; BONES = {k: v for k, v in T.items()}
    green = mat('cat_seg', PAL['green'], rough=0.3); cream = mat('cream', PAL['cream'], rough=0.4)
    spot = mat('cat_spot', PAL['orange'], rough=0.3); dark = mat('cat_foot', PAL['body'], rough=0.3)
    parts = []
    C, R = (0, 0.175, 0), (0.115, 0.115, 0.105)
    parts.append((ellipsoid('seg', C, R, green), ['Hips', 'Spine'], 4))
    parts.append((ellipsoid('segbelly', (0, 0.150, 0.045), (0.085, 0.080, 0.068), cream), ['Hips'], 4))
    for i, d in enumerate(((0.55, 0.55, 0.3), (-0.55, 0.55, 0.3), (0.85, 0.1, -0.3), (-0.85, 0.1, -0.3), (0, 0.8, -0.5))):
        p, n = on_ellipsoid(C, R, d); parts.append((flat_disc('sspot%d' % i, p, n, 0.024, spot, th=0.006), ['Hips', 'Spine'], 4))
    for side, Sd in ((1, 'Left'), (-1, 'Right')):
        x = side * 0.055
        parts.append((capsule('sleg' + Sd, (x, 0.090, 0), (x, 0.030, 0), 0.020, dark), [Sd + 'UpLeg', Sd + 'Leg'], 4))
        parts.append((ellipsoid('sfoot' + Sd, (x, 0.020, 0.018), (0.030, 0.022, 0.048), dark, cut=[((0, 0.0005, 0), (0, -1, 0))]),
                      [Sd + 'Foot', Sd + 'ToeBase'], 3))
    arm = build_armature('caterpillar_seg', 1.0, T)
    objs = []
    for ob, bones, pw in parts: skin(ob, bones, pw); objs.append(ob)
    with bpy.context.temp_override(active_object=objs[0], selected_editable_objects=objs): bpy.ops.object.join()
    objs[0].name = 'body'; bind([objs[0]], arm, 1.0)
    path = os.path.join(OUT, 'caterpillar_seg.glb'); export(path)
    props['caterpillar_seg'] = dict(joints_gltf={k: list(v[0]) for k, v in T.items()}, hips_y=0.120, lead_hips_y=J['Hips'][1],
                                    hips_y_scale=round(0.120 / J['Hips'][1], 4), spacing_m=0.21, delay_beats_per_segment=1)
    BONES = keepB
    print('[bugs] caterpillar_seg -> %s' % path)

def main():
    props = {}
    pj = os.path.join(OUT, 'proportions.json')
    if os.path.exists(pj) and ONLY: props = json.load(open(pj)).get('bugs', {})
    for bug in STYLE:
        if ONLY and bug not in ONLY: continue
        build_one(bug, props)
    if not ONLY or 'caterpillar_seg' in ONLY or 'caterpillar' in ONLY: build_segment(props)
    H = H0; hipj = J['LeftUpLeg'][1]; knee = J['LeftLeg'][1]
    tip_y = J['LeftArm'][1] - (L_UP + L_FO + L_HAND)       # fingertip with the arm hanging straight down
    spec = dict(
        frame='glTF: metres, +Y up, faces +Z, left = +X, soles y=0; rest = A-pose (arms 45 deg down)',
        design_height_m=H, ladybug_height_m=0.70, ladybug_scale=round(0.70 / H, 5),
        head_body_mass=dict(spec_frac=0.45, from_y=0.495, to_y=0.90, frac=round((0.90 - 0.495) / H, 3),
                            note='head ellipsoid y 0.570-0.900 + fused thorax 0.445-0.625 (+ antennae above)'),
        leg=dict(spec_frac=0.30, hip_joint_y=hipj, frac=round(hipj / H, 3)),
        arm=dict(shoulder_y=J['LeftArm'][1], upper=L_UP, fore=L_FO, hand=L_HAND, hanging_tip_y=round(tip_y, 4),
                 mid_thigh_y=round((hipj + knee) / 2, 4)),
        foot=dict(length=round(L_FOOT, 4), hand=L_HAND, ratio=round(L_FOOT / L_HAND, 3)),
        finger_layout_source=FING_SRC, bugs=props)
    json.dump(spec, open(pj, 'w'), indent=1)
    print('[bugs] proportions ->', pj)

if __name__ == "__main__":   # Blender --python runs this as __main__; importable for stationery/build/build_stationery.py
    main()

"""s06_faceit.py -- blender -b WD/s04_head.blend -P s06_faceit.py -- WD   (adapted from bakeoff/faceit_spike/tools/s04_faceit.py)
Landmarks come from the CHARACTER's MediaPipe points (WD/mp_char.json, eyes refined): after the fit the head's features sit on them.
Loads ARKIT (52) + PHONEMES + TONGUE expression sets.
Faceit end to end, headless: register -> vertex groups -> landmarks (from MediaPipe front-render points, TPS warp of the
Faceit template, +Y raycast = Faceit's own projection) -> generate rig -> smart bind -> ARKit expressions -> bake shape keys.
Writes OUTDIR/s04_<stage>.blend after each stage and OUTDIR/s06_log.json."""
import bpy, bmesh, sys, json, traceback
import numpy as np
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
OUT = sys.argv[sys.argv.index('--') + 1]
LOG = []
def log(step, ok, how):
    LOG.append({'step': step, 'ok': ok, 'how': how}); print('STEP', step, ok, how, flush=True)
    json.dump(LOG, open(OUT + '/s06_log.json', 'w'), indent=1)
def save(tag): bpy.ops.wm.save_as_mainfile(filepath=f'{OUT}/s06_{tag}.blend', copy=True)
def sel(objs, active):
    bpy.context.view_layer.update()
    for o in bpy.data.objects:
        if o.name in bpy.context.view_layer.objects: o.select_set(False)
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active = active
from bl_ext.user_default.faceit.core import faceit_utils as futils, faceit_data as fdata

scene = bpy.context.scene
head = bpy.data.objects['Head']
# split multi-part proxies into the per-group objects Faceit's object-mode assignment expects
def split(obj, pred, name):
    new = obj.copy(); new.data = obj.data.copy(); new.name = name; obj.users_collection[0].objects.link(new)
    bm = bmesh.new(); bm.from_mesh(new.data); bm.verts.ensure_lookup_table()
    mw = new.matrix_world
    # whole loose parts: keep part if pred(centroid)
    seen = set(); kill = []
    for v in bm.verts:
        if v.index in seen: continue
        comp = []; st = [v]
        while st:
            x = st.pop()
            if x.index in seen: continue
            seen.add(x.index); comp.append(x); st += [e.other_vert(x) for e in x.link_edges]
        c = sum((mw @ x.co for x in comp), V()) / len(comp)
        if not pred(c): kill += comp
    bmesh.ops.delete(bm, geom=kill, context='VERTS'); bm.to_mesh(new.data); bm.free()
    return new
eyeL = bpy.data.objects['Eye.L']; eyeR = bpy.data.objects['Eye.R']
teeth = bpy.data.objects['Teeth']; tongue = bpy.data.objects['Tongue']
tz = sum((teeth.matrix_world @ v.co).z for v in teeth.data.vertices) / len(teeth.data.vertices)
teethU = split(teeth, lambda c: c.z > tz, 'Teeth.U'); teethL = split(teeth, lambda c: c.z <= tz, 'Teeth.L')
bpy.data.objects.remove(teeth)
parts = [head, eyeL, eyeR, teethU, teethL, tongue]
print('parts', [(o.name, len(o.data.vertices)) for o in parts])

# ---- 1. register objects
try:
    sel(parts, head)
    r = bpy.ops.faceit.add_facial_part('EXEC_DEFAULT')
    log('register objects', r == {'FINISHED'} and len(scene.faceit_face_objects) == 6, f'faceit.add_facial_part EXEC with all parts selected -> {r}, {len(scene.faceit_face_objects)} objects')
except Exception as e: log('register objects', False, repr(e)); traceback.print_exc()

# ---- 2. vertex groups (object mode = all verts of the object)
for o, g, piv in [(head, 'main', False), (eyeL, 'left_eyeball', True), (eyeR, 'right_eyeball', True), (teethU, 'upper_teeth', False),
                  (teethL, 'lower_teeth', False), (tongue, 'tongue', False)]:
    try:
        sel([o], o)
        r = bpy.ops.faceit.assign_group('EXEC_DEFAULT', vertex_group=g, is_pivot_group=piv)
        ok = r == {'FINISHED'} and o.vertex_groups.get('faceit_' + g) is not None
        log(f'assign group {g}', ok, f'faceit.assign_group EXEC on {o.name} (object mode) -> {r}')
    except Exception as e: log(f'assign group {g}', False, repr(e)); traceback.print_exc()
save('setup')

# ---- 3. landmarks
try:  # the operator's modal mouse phase is replaced; its execute part needs a 3D view (view_selected), so replicate it
    sel([], None)
    try:
        r = bpy.ops.faceit.facial_landmarks('EXEC_DEFAULT'); log('facial_landmarks op EXEC', True, str(r))
    except Exception as e:
        log('facial_landmarks op EXEC', False, 'needs a 3D view: ' + repr(e).split('\n')[0][:160])
    lm = bpy.data.objects.get('facial_landmarks')
    if lm is None:
        with bpy.data.libraries.load(fdata.get_landmarks_file()) as (a, b): b.objects = [n for n in a.objects if n == 'facial_landmarks']
        lm = b.objects[0]; futils.get_faceit_collection().objects.link(lm)
    lm.location = (0, 0, 0); lm.rotation_euler = (0, 0, 0); lm.scale = (1, 1, 1)
    print('lm modifiers', [m.type for m in lm.modifiers])
    T = np.array([[v.co.x, v.co.z] for v in lm.data.vertices])
    cam = json.load(open(OUT + '/front_char_cam.json')); mp = json.load(open(OUT + '/mp_char.json'))
    MIDS = [1, 4, 5, 6, 168, 197, 195, 0, 17, 152, 13, 14]
    MX = float(np.mean([(mp[i][0] - .5) * cam['ortho'] + cam['cx'] for i in MIDS]))   # face midline (landmarks mirror about it)
    lm.location.x = MX
    def P(*ids):  # mean of MediaPipe points -> (x - midline, z) on the front plane
        u = np.mean([mp[i][0] for i in ids]); v = np.mean([mp[i][1] for i in ids])
        return np.array([(u - .5) * cam['ortho'] + cam['cx'] - MX, cam['cz'] + (.5 - v) * cam['ortho']])
    def L(a, b, t): return a + (b - a) * t
    lipc = P(0, 13, 14, 17)
    A = {1: P(152), 2: P(200), 3: P(18), 5: P(14, 17), 8: P(0, 13), 7: L(P(291), lipc, .08), 6: P(405, 402), 9: P(269, 311),
         10: P(2), 11: P(1), 21: P(168),
         18: L(P(362), P(263), .04), 28: L(P(263), P(362), .04), 23: P(384), 27: P(386), 29: P(388), 17: P(381), 19: P(374), 24: P(390),
         26: P(286), 31: P(257), 33: P(259), 32: P(260),
         30: P(285, 336), 34: P(282, 334), 35: P(276, 300),
         4: P(377, 400), 12: P(365, 397), 22: P(288, 361), 37: P(454), 40: P(251, 389)}
    src = np.array([T[i] for i in A]); dst = np.array([A[i] for i in A])
    # thin plate spline (x,z) template -> face, for the unmapped verts (0, 13-16, 20, 25, 36, 38, 39)
    def U(r): return np.where(r > 0, r * r * np.log(r + 1e-12), 0)
    n = len(src); K = U(np.linalg.norm(src[:, None] - src[None], axis=2)); Pm = np.hstack([np.ones((n, 1)), src])
    M = np.zeros((n + 3, n + 3)); M[:n, :n] = K + 1e-6 * np.eye(n); M[:n, n:] = Pm; M[n:, :n] = Pm.T
    W = np.linalg.solve(M, np.vstack([dst, np.zeros((3, 2))]))
    Q = np.hstack([U(np.linalg.norm(T[:, None] - src[None], axis=2)), np.ones((len(T), 1)), T]) @ W
    for i, p in A.items(): Q[i] = p
    mids = [0, 1, 2, 3, 6, 9, 14, 21, 36, 65]  # LANDMAKRS_MID_VERTICES_DICT (symmetric mesh uses its own indices <41)
    for i in range(len(Q)):
        if abs(T[i][0]) < 1e-4: Q[i][0] = 0.0
    # +Y projection onto faceit_main (what faceit.project_landmarks does with a shrinkwrap); step inward on silhouette misses
    dg = bpy.context.evaluated_depsgraph_get(); bvh = BVHTree.FromObject(head, dg)
    hm = head.matrix_world; hmi = hm.inverted()
    miss = []
    for i, (x, z) in enumerate(Q):
        hit = None
        for k in range(12):
            xx = x * (1 - .02 * k) + MX
            o = hmi @ V((xx, -2.0, z)); d = (hmi.to_3x3() @ V((0, 1, 0))).normalized()
            loc, nrm, fi, dist = bvh.ray_cast(o, d)
            if loc is not None: hit = hm @ loc; break
        if hit is None: miss.append(i); hit = V((x + MX, -0.1, z))
        elif k: miss.append((i, k))
        lm.data.vertices[i].co = hit - V((MX, 0, 0))
    lm["state"] = 4
    scene.faceit_asymmetric = False
    log('landmarks placed + projected', True, f'loaded template from FaceitLandmarks.blend, {len(A)} verts from MediaPipe FaceLandmarker on a CPU front render, rest TPS-warped, raycast +Y; misses/inward steps: {miss}')
    json.dump({'mx': MX, 'world': [list(lm.matrix_world @ v.co) for v in lm.data.vertices], 'anchors': list(A)}, open(OUT + '/landmarks.json', 'w'))
except Exception as e: log('landmarks', False, repr(e)); traceback.print_exc()
save('landmarks')

# ---- 4. rig
try:
    sel([], None)
    r = bpy.ops.faceit.generate_rig('EXEC_DEFAULT')
    rig = bpy.data.objects.get('FaceitRig')
    log('generate rig', r == {'FINISHED'} and rig is not None, f'faceit.generate_rig EXEC -> {r}; bones={len(rig.data.bones) if rig else 0}')
except Exception as e: log('generate rig', False, repr(e)); traceback.print_exc()
save('rig')
try:
    sel([], None)
    r = bpy.ops.faceit.smart_bind('EXEC_DEFAULT')
    nw = len([g for g in head.vertex_groups if g.name.startswith('DEF')])
    log('smart bind', r == {'FINISHED'} and nw > 0, f'faceit.smart_bind EXEC -> {r}; DEF groups on head={nw}')
except Exception as e: log('smart bind', False, repr(e)); traceback.print_exc()
save('bind')

# ---- 5. ARKit expressions
try:
    sel([], None)
    r = bpy.ops.faceit.append_action_to_faceit_rig('EXEC_DEFAULT', expressions_type='ARKIT', load_method='OVERWRITE')
    log('load ARKit expressions', r == {'FINISHED'}, f'faceit.append_action_to_faceit_rig EXEC ARKIT -> {r}; list={len(scene.faceit_expression_list)}')
except Exception as e: log('load ARKit expressions', False, repr(e)); traceback.print_exc()
for typ in ('PHONEMES', 'TONGUE'):
    try:
        sel([], None)
        r = bpy.ops.faceit.append_action_to_faceit_rig('EXEC_DEFAULT', expressions_type=typ, load_method='APPEND')
        log('load ' + typ, r == {'FINISHED'}, f'append {typ} -> {r}; list={len(scene.faceit_expression_list)}')
    except Exception as e: log('load ' + typ, False, repr(e)); traceback.print_exc()
save('expr')
try:
    sel([], None)
    r = bpy.ops.faceit.generate_shapekeys('EXEC_DEFAULT')
    sk = head.data.shape_keys
    names = [k.name for k in sk.key_blocks] if sk else []
    log('bake shape keys', r == {'FINISHED'} and len(names) > 50, f'faceit.generate_shapekeys EXEC -> {r}; head shape keys={len(names)}')
    json.dump(names, open(OUT + '/shape_keys.json', 'w'))
except Exception as e: log('bake shape keys', False, repr(e)); traceback.print_exc()
for o in bpy.data.objects:
    if o.type == 'MESH' and o.data.shape_keys and o.data.shape_keys.animation_data: o.data.shape_keys.animation_data.action = None
save('baked')

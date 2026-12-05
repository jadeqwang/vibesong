# blender -b build/TAG.blend -P tools/lipsub23.py -- TAG [k=v ...] : r22 open mouths. LIP RIM SUBDIVISION with curved placement in the OPEN keys.
# Run AFTER tools/jawsub.py (old vertex order is kept by both), BEFORE tools/export_base.py. Saves the blend and re-exports the glb.
# Why: the lip grid has 38 columns, packed at the corners; in x_sing / x_surprised the lower lip is 4 edges of 10-13 mm = the opening is a polygon (judges: 'faceted opening').
# How: every column gap of the liprim21 grid (build/TAG_rim21.npz: rings Z..A, G, H, inner rows) whose open-pose edge is longer than `seg` gets 1..`maxcuts` cuts
#   (bmesh.ops.subdivide_edges on the ring edges of that strip, grid fill: uvs / weights / every key interpolated linearly, no T-junctions). The new vertices stay LINEAR
#   in the closed poses (Basis, blink, smile: the sealed parting line is untouched) and go onto a Catmull-Rom curve through the old ring vertices in the open keys.
# k=v: seg=0.0032 maxcuts=3 keys=x_sing,x_surprised,u_mouth-open
import bpy, bmesh, sys, numpy as np
from mathutils import Vector
W = '/home/jade/Documents/vibesong/work/jade_r15'; a = sys.argv[sys.argv.index('--') + 1:]; TAG = a[0]; Q = dict(x.split('=') for x in a[1:] if '=' in x)
SEG = float(Q.get('seg', 0.0032)); MAXC = int(Q.get('maxcuts', 3)); OKEYS = Q.get('keys', 'x_sing,x_surprised,u_mouth-open').split(',')
body = bpy.data.objects['Body']; me = body.data; n0 = len(me.vertices); kbs = me.shape_keys.key_blocks
if me.get('lipsub23'): print('LIPSUB23 already applied: nothing done'); sys.exit(0)
def get(coll, attr, k, dt=np.float64):
    x = np.zeros(len(coll) * k, dt); coll.foreach_get(attr, x); return x.reshape(-1, k) if k > 1 else x
R = np.load(f'{W}/build/{TAG}_rim21.npz'); HL, OUT, INN = R['HL'], R['OUT'], R['INN']; NC = len(HL)
SEQ = np.concatenate([OUT[:, ::-1], HL[:, None], INN], 1)   # per column: Z A B C D E F G H I J K L M
NR = SEQ.shape[1]
lv = get(me.loops, 'vertex_index', 1, np.int32); ln = get(me.corner_normals, 'vector', 3); nc = np.zeros((n0, 3)); np.add.at(nc, lv, ln); nc /= np.maximum(np.linalg.norm(nc, axis=1, keepdims=True), 1e-9)
keys0 = {kb.name: get(kb.data, 'co', 3) for kb in kbs}; Po = keys0['x_sing'] if 'x_sing' in keys0 else keys0[kbs[0].name]
ca = np.full(n0, -1.0); cb = np.full(n0, -1.0); rg = np.full(n0, -1.0)
for c in range(NC):
    for r in range(NR):
        v = SEQ[c, r]
        if rg[v] < 0: ca[v] = c; cb[v] = (c + NC // 2) % NC; rg[v] = r
L = dict(ls_ca=ca, ls_cb=cb, ls_rg=rg, ls_nx=nc[:, 0], ls_ny=nc[:, 1], ls_nz=nc[:, 2])
for k, v in L.items(): at = me.attributes.new(k, 'FLOAT', 'POINT'); at.data.foreach_set('value', v.astype(np.float32))
bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table(); groups = {}
for c in range(NC):
    c1 = (c + 1) % NC; ln_ = max(np.linalg.norm(Po[SEQ[c, r]] - Po[SEQ[c1, r]]) for r in (5, 6, 8)); cuts = int(np.clip(np.ceil(ln_ / SEG) - 1, 0, MAXC))   # rings E, F, H
    if cuts < 1: continue
    for r in range(int(Q.get('r0', 1)), NR):   # ring Z stays uncut (r0=1): its outer neighbours live in other uv islands; cutting that edge gave a notch on the cupid's bow in the NEUTRAL face
        if SEQ[c, r] == SEQ[c1, r]: continue
        e = bm.edges.get((bm.verts[SEQ[c, r]], bm.verts[SEQ[c1, r]]))
        if e is not None: groups.setdefault(cuts, set()).add(e)
ncut = {k: len(v) for k, v in groups.items()}
for cuts, es in sorted(groups.items()):
    es = [e for e in es if e.is_valid]
    bmesh.ops.subdivide_edges(bm, edges=es, cuts=cuts, use_grid_fill=True, smooth=0.0, quad_corner_type='INNER_VERT')
bm.to_mesh(me); bm.free(); me.update(); n1 = len(me.vertices)
A = {k: get(me.attributes[k].data, 'value', 1) for k in L}
kbs = me.shape_keys.key_blocks; new = np.arange(n0, n1); rr = A['ls_rg'][new]; onr = (np.abs(rr - np.round(rr)) < 1e-3) & (rr >= 0) & (A['ls_ca'][new] >= 0)
ri = np.round(rr).astype(int); fa = A['ls_ca'][new]; fb = A['ls_cb'][new]
# column parameter: layer a is right unless the gap wraps 37 -> 0 (then b, shifted by half a loop, is continuous)
wrap = np.zeros(len(new), bool); u = fa.copy()
ub = (fb - NC // 2) % NC   # valid where b did not wrap
# a gap c -> c+1 without wrap: frac(a) consistent with frac(b); the wrap gap of a (37 -> 0) gives a in (0, 37): detect by comparing with b
dif = np.abs(((fa - ub + NC / 2) % NC) - NC / 2); u = np.where(dif < 1e-2, fa, ub)
def cr(p0, p1, p2, p3, t):
    t = t[:, None]; return 0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t * t * t)
sel = np.nonzero(onr)[0]; c0 = np.floor(u[sel] + 1e-6).astype(int) % NC; t = u[sel] - np.floor(u[sel] + 1e-6); r_ = ri[sel]; mx = 0.0
for kb in kbs:
    if kb.name not in OKEYS: continue
    c = get(kb.data, 'co', 3); p = [c[SEQ[(c0 + o) % NC, r_]] for o in (-1, 0, 1, 2)]; tgt = cr(*p, t); lin = p[1] * (1 - t[:, None]) + p[2] * t[:, None]
    d = tgt - lin; mx = max(mx, float(np.linalg.norm(d, axis=1).max())); c[new[sel]] = c[new[sel]] + d; kb.data.foreach_set('co', c.reshape(-1))
nn = np.stack([A['ls_nx'], A['ls_ny'], A['ls_nz']], 1); nn /= np.maximum(np.linalg.norm(nn, axis=1, keepdims=True), 1e-9); nn[:n0] = nc
me.normals_split_custom_set_from_vertices([Vector(x) for x in nn]); me.update()
for k in L: me.attributes.remove(me.attributes[k])
me['lipsub23'] = 1; me.calc_loop_triangles()
print(f'LIPSUB23 {TAG} strips cut {ncut} | verts {n0} -> {n1} (on rings {int(onr.sum())}) | tris {len(me.loop_triangles)} | max curve offset mm {mx * 1000:.2f}')
bpy.ops.wm.save_mainfile()
for ob in bpy.data.objects: ob.select_set(ob.type in ('MESH', 'ARMATURE'))
bpy.ops.export_scene.gltf(filepath=f'{W}/build/{TAG}.glb', export_format='GLB', use_selection=True, export_yup=True, export_apply=False, export_morph=True, export_morph_normal=False, export_skins=True, export_animations=False, export_def_bones=False, export_image_format='AUTO')
print('LIPSUB23 exported', TAG)

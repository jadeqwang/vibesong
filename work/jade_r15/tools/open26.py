# blender -b build/TAG.blend -P tools/open26.py -- TAG [k=v ...] : r23 open3 (env O26=1 in build26_open; unset = q8, the step is not run).
# Run AFTER tools/sock24.py (needs its 'o24' colour attribute and lipsub23's 'ls_rg' / 'ls_ca' ring attributes), BEFORE normsmooth24 / export_base. Saves the blend, re-exports the glb.
#  rim=1   BLUE channel of the Body colour attribute 'o24' = 1 - m, m = INNER-RIM mask from the liprim21 ring index (ls_rg: Z=0 A=1 .. F=6 G=7 H=8 parting, I.. inner): 0 up to ring r0,
#          1 from ring r1 inwards; beside the mouth corners (within `cw` m of a corner column along the parting line, rest pose) the ramp starts `cshift` rings earlier (the M23_WIDE rim
#          texels unrolled there show as pale flaps). paint_skin o26_rim (pose-driven through o24_lipopen, default 0) fades those texels into the cavity colour: the opening edge becomes
#          a soft interpolated shade inside the lip rim instead of the polygonal lip-texel / sock border. White = no effect; closed poses never read it.
#          lowk = mask multiplier on the lower-lip columns (rings up to H) away from the corners.
#  bag=1   bag vertices (sock + inner rings) get mask 1.  tsx=k: Tongue widened by k about the midline in the open keys (okeys).
#  tup=mm  upper library teeth raised by tup mm in the keys listed in tkeys (the drawn tooth band is shorter than the model's in sing).
import bpy, sys, numpy as np
W = '/home/jade/Documents/vibesong/work/jade_r15'; a = sys.argv[sys.argv.index('--') + 1:]; TAG = a[0]; Q = dict(x.split('=') for x in a[1:] if '=' in x); g = lambda k, d: float(Q.get(k, d))
def get(coll, attr, k, dt=np.float64):
    x = np.zeros(len(coll) * k, dt); coll.foreach_get(attr, x); return x.reshape(-1, k) if k > 1 else x
body = bpy.data.objects['Body']; me = body.data; n = len(me.vertices); sst = lambda a_, b_, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a_) / (b_ - a_), 0, 1))
if g('rim', 1) > 0:
    P0 = get(me.shape_keys.key_blocks[0].data, 'co', 3); R = np.load(f'{W}/build/{TAG}_rim21.npz'); HL, OUT, INN = R['HL'], R['OUT'], R['INN']; SEQ = np.concatenate([OUT[:, ::-1], HL[:, None], INN], 1)
    rg = np.full(n, -1.0)
    for r in range(SEQ.shape[1]): v = SEQ[:, r]; rg[v] = np.where(rg[v] < 0, r, rg[v])   # ring index of the grid vertices (first hit wins, like lipsub23)
    cl, cr = HL[int(np.argmin(P0[HL, 0]))], HL[int(np.argmax(P0[HL, 0]))]; dc = np.minimum(np.linalg.norm(P0 - P0[cl], axis=1), np.linalg.norm(P0 - P0[cr], axis=1))
    cs = g('cshift', 1.5) * (1 - sst(0.5 * g('cw', 0.010), g('cw', 0.010), dc)); r0, r1 = g('r0', 4.5), g('r1', 6.5)
    m = np.where(rg >= 0, sst(r0, r1, rg + cs), 0.0); known = rg >= 0
    lowv = np.zeros(n, bool); lowv[SEQ[R['low'].astype(bool)].reshape(-1)] = True; cfull = 1 - sst(0.5 * g('cw', 0.010), g('cw', 0.010), dc)   # lower-lip columns: mask x lowk away from the corners (the drawn tongue meets the pale inner lower lip)
    m = m * np.where(lowv & (rg <= 8), g('lowk', 1.0) + (1 - g('lowk', 1.0)) * cfull, 1.0)
    lv = get(me.loops, 'vertex_index', 1, np.int32); uv = get(me.uv_layers[0].data, 'uv', 2); sw = (np.abs(uv[:, 1] - 0.05) < 0.012) & (uv[:, 0] > 0.125) & (uv[:, 0] < 0.18)
    cnt = np.zeros(n); np.add.at(cnt, lv, 1.0); ins = np.zeros(n); np.add.at(ins, lv, sw.astype(float)); SOCK = (ins == cnt) & (cnt > 0)
    ed = get(me.edges, 'vertices', 2, np.int32); zone = known.copy()
    for _ in range(2): nb = np.zeros(n, bool); nb[ed[zone[ed[:, 0]], 1]] = True; nb[ed[zone[ed[:, 1]], 0]] = True; zone |= nb
    isnew = ~known & zone & ~SOCK   # lipsub23 cuts inside the strips + the skin ring outside Z: harmonic fill (sock24 pattern)
    for _ in range(60):
        s_ = np.zeros(n); k_ = np.zeros(n); np.add.at(s_, ed[:, 0], m[ed[:, 1]]); np.add.at(s_, ed[:, 1], m[ed[:, 0]]); np.add.at(k_, ed[:, 0], 1.0); np.add.at(k_, ed[:, 1], 1.0); m[isnew] = (s_ / np.maximum(k_, 1))[isnew]
    if g('bag', 1) > 0: m[SOCK | (rg > 8)] = 1.0   # the whole mouth bag takes the one cavity colour (no pleats where bag rings and sock ramp alternate)
    ca = me.color_attributes['o24']; col = get(ca.data, 'color', 4, np.float32); col[:, 2] = 1.0 - m; ca.data.foreach_set('color', col.reshape(-1))
    me.color_attributes.active_color = ca; me.color_attributes.render_color_index = list(me.color_attributes).index(ca); me.update()
    print('OPEN26 rim mask: ring verts', int((rg >= 0).sum()), 'mask > .5', int((m > 0.5).sum()), 'r0 r1 cshift cw', r0, r1, g('cshift', 1.5), g('cw', 0.010))
if g('tup', 0) != 0:
    o = bpy.data.objects['Teeth']; kb = o.data.shape_keys.key_blocks; B = get(kb[0].data, 'co', 3); up = B[:, 2] > np.median(B[:, 2])
    for kn in Q.get('tkeys', 'x_sing').split(','):
        if kn in kb: P = get(kb[kn].data, 'co', 3); P[up, 2] += g('tup', 0) * 0.001; kb[kn].data.foreach_set('co', P.reshape(-1)); print('OPEN26 upper teeth', int(up.sum()), 'verts raised', g('tup', 0), 'mm in', kn)
if g('tsx', 1) != 1:   # tongue widened about the midline in the open keys (the drawn tongue fills the lower opening from corner to corner)
    o = bpy.data.objects['Tongue']; kb = o.data.shape_keys.key_blocks
    for kn in Q.get('okeys', 'x_sing,x_surprised,u_mouth-open').split(','):
        if kn in kb: P = get(kb[kn].data, 'co', 3); P[:, 0] *= g('tsx', 1); kb[kn].data.foreach_set('co', P.reshape(-1)); print('OPEN26 tongue x scale', g('tsx', 1), 'in', kn)
bpy.ops.wm.save_mainfile()
for ob in bpy.data.objects: ob.select_set(ob.type in ('MESH', 'ARMATURE'))
bpy.ops.export_scene.gltf(filepath=f'{W}/build/{TAG}.glb', export_format='GLB', use_selection=True, export_yup=True, export_apply=False, export_morph=True, export_morph_normal=False, export_skins=True, export_animations=False, export_def_bones=False, export_image_format='AUTO', export_vertex_color='ACTIVE', export_all_vertex_colors=False)
print('OPEN26', TAG, 'done')

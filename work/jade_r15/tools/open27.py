# blender -b build/TAG.blend -P tools/open27.py -- TAG [k=v ...] : r24 mouth (env M27=1 in build; unset = q10b, the step is not run). Run AFTER tools/open26.py, BEFORE normsmooth24 / export_base.
# Tongue reshaped in the OPEN keys only (okeys) so it reads like the drawn one: resting on the lower lip / teeth, filling the lower opening from side to side, rising towards the palate so its
# top edge is lost in the cavity shadow (paint_mouth depth fade ends at the crest: look MH_Tongue depth1) instead of showing as a lit horizon with dark gaps beside a small trapezoid.
#  t = 0 at the tongue tip .. 1 at the root (rest-pose y of that key).  fwd=mm: tip pulled forward (x (1-t)); wf=k: front widened x (1 + wf (1-t)^wp); rise=mm: body raised (smoothstep t r0..r1);
#  tip=mm: tip raised; bowl=mm: sides raised by bowl * (x / xmax)^2 (the drawn tongue cups up to the lip corners).
import bpy, sys, numpy as np
W = '/home/jade/Documents/vibesong/work/jade_r15'; a = sys.argv[sys.argv.index('--') + 1:]; TAG = a[0]; Q = dict(x.split('=') for x in a[1:] if '=' in x); g = lambda k, d: float(Q.get(k, d))
def get(coll, attr, k, dt=np.float64):
    x = np.zeros(len(coll) * k, dt); coll.foreach_get(attr, x); return x.reshape(-1, k) if k > 1 else x
sst = lambda a_, b_, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a_) / (b_ - a_), 0, 1))
o = bpy.data.objects['Tongue']; kb = o.data.shape_keys.key_blocks
for kn in Q.get('okeys', 'x_sing,x_surprised,u_mouth-open').split(','):
    if kn not in kb: continue
    P = get(kb[kn].data, 'co', 3); s = float(Q.get('s_' + kn, 1.0)); yf, yb = P[:, 1].min(), P[:, 1].max(); t = (P[:, 1] - yf) / (yb - yf); xm = np.abs(P[:, 0]).max()
    P[:, 0] *= 1 + s * g('wf', 0) * (1 - t) ** g('wp', 1.0)
    P[:, 2] += s * 0.001 * (g('rise', 0) * sst(g('r0', 0.1), g('r1', 0.6), t) + g('tip', 0) * (1 - t) + g('bowl', 0) * (P[:, 0] / xm) ** 2 * (1 - t) ** g('bp', 1.0))
    P[:, 1] -= s * 0.001 * g('fwd', 0) * (1 - t)
    kb[kn].data.foreach_set('co', P.reshape(-1)); print('OPEN27 tongue', kn, 'scale', s, 'tip y z', round(P[:, 1].min(), 4), round(P[np.argmin(P[:, 1]), 2], 4), 'crest z', round(P[:, 2].max(), 4), 'half width', round(np.abs(P[:, 0]).max(), 4))
if g('ls', 0) > 0:   # lower-lip SIDE columns: rim mask (1 - COLOR.b of 'o24', open26) starts `ls` rings earlier between the corner and `c1` m from it (fades c0..c1): the unrolled inner lower lip beside
    # the tongue shows as a lit straight wedge from the corner to the lip middle (trapezoid opening); the drawn opening is a U whose sides are in the cavity shadow. Upper lip untouched.
    body = bpy.data.objects['Body']; me = body.data; n = len(me.vertices); P0 = get(me.shape_keys.key_blocks[0].data, 'co', 3); R = np.load(f'{W}/build/{TAG}_rim21.npz'); HL, OUT, INN = R['HL'], R['OUT'], R['INN']
    SEQ = np.concatenate([OUT[:, ::-1], HL[:, None], INN], 1); rg = np.full(n, -1.0)
    for r in range(SEQ.shape[1]): v = SEQ[:, r]; rg[v] = np.where(rg[v] < 0, r, rg[v])
    cl, cr = HL[int(np.argmin(P0[HL, 0]))], HL[int(np.argmax(P0[HL, 0]))]; dc = np.minimum(np.linalg.norm(P0 - P0[cl], axis=1), np.linalg.norm(P0 - P0[cr], axis=1))
    lowv = np.zeros(n, bool); lowv[SEQ[R['low'].astype(bool)].reshape(-1)] = True
    m2 = np.where((rg >= 0) & lowv, sst(g('lr0', 3.5), g('lr1', 8.5), rg + g('ls', 0) * (1 - sst(g('c0', 0.008), g('c1', 0.016), dc))), 0.0); known = rg >= 0
    ed = get(me.edges, 'vertices', 2, np.int32).astype(np.int64); zone = known.copy()
    for _ in range(2): nb = np.zeros(n, bool); nb[ed[zone[ed[:, 0]], 1]] = True; nb[ed[zone[ed[:, 1]], 0]] = True; zone |= nb
    isnew = ~known & zone
    for _ in range(60):
        s_ = np.zeros(n); k_ = np.zeros(n); np.add.at(s_, ed[:, 0], m2[ed[:, 1]]); np.add.at(s_, ed[:, 1], m2[ed[:, 0]]); np.add.at(k_, ed[:, 0], 1.0); np.add.at(k_, ed[:, 1], 1.0); m2[isnew] = (s_ / np.maximum(k_, 1))[isnew]
    ca = me.color_attributes['o24']; col = get(ca.data, 'color', 4, np.float32); dom = ca.domain; idx = get(me.loops, 'vertex_index', 1, np.int32) if dom == 'CORNER' else np.arange(n)
    b0 = col[:, 2].copy(); col[:, 2] = np.minimum(col[:, 2], 1.0 - m2[idx]); ca.data.foreach_set('color', col.reshape(-1)); me.update()
    print('OPEN27 lower-side rim mask: elements darkened', int((col[:, 2] < b0 - 0.02).sum()), 'ls', g('ls', 0), 'c0 c1', g('c0', 0.008), g('c1', 0.016))
if g('lu', 0) != 0:   # lower-lip SIDES lowered in the open keys (Body): the inner / upper part of the lower lip (rings lur0..lur1 of the liprim21 grid and everything inside) drops by lu mm between the
    # corner and the lip middle (weight 0 at the corner, full from uc0 to uc1 m away from it, 0 again at the middle third: bump), so the opening's lower edge is the drawn U, not a V / trapezoid
    # with lit inner-lip wedges. Keys only (rest pose untouched); lipsub23 vertices by harmonic fill.
    body = bpy.data.objects['Body']; me = body.data; n = len(me.vertices); bk = me.shape_keys.key_blocks; P0 = get(bk[0].data, 'co', 3); R = np.load(f'{W}/build/{TAG}_rim21.npz'); HL, OUT, INN = R['HL'], R['OUT'], R['INN']
    SEQ = np.concatenate([OUT[:, ::-1], HL[:, None], INN], 1); rg = np.full(n, -1.0)
    for r in range(SEQ.shape[1]): v = SEQ[:, r]; rg[v] = np.where(rg[v] < 0, r, rg[v])
    cl, cr = HL[int(np.argmin(P0[HL, 0]))], HL[int(np.argmax(P0[HL, 0]))]; dc = np.minimum(np.linalg.norm(P0 - P0[cl], axis=1), np.linalg.norm(P0 - P0[cr], axis=1)); hw = 0.5 * abs(P0[cr, 0] - P0[cl, 0])
    lowv = np.zeros(n, bool); lowv[SEQ[R['low'].astype(bool)].reshape(-1)] = True; known = rg >= 0
    wc = sst(g('uc0', 0.001), g('uc1', 0.006), dc) * (1 - sst(g('um0', 0.55), g('um1', 0.95), dc / hw))
    d = np.where(known & lowv, wc * sst(g('lur0', 2.0), g('lur1', 6.0), rg), 0.0)
    ed = get(me.edges, 'vertices', 2, np.int32).astype(np.int64); zone = known.copy()
    for _ in range(3): nb = np.zeros(n, bool); nb[ed[zone[ed[:, 0]], 1]] = True; nb[ed[zone[ed[:, 1]], 0]] = True; zone |= nb
    isnew = ~known & zone; rim = np.zeros(n, bool); z2 = zone.copy(); nb = np.zeros(n, bool); nb[ed[z2[ed[:, 0]], 1]] = True; nb[ed[z2[ed[:, 1]], 0]] = True; fixed0 = nb & ~zone   # outside ring stays 0
    for _ in range(80):
        s_ = np.zeros(n); k_ = np.zeros(n); np.add.at(s_, ed[:, 0], d[ed[:, 1]]); np.add.at(s_, ed[:, 1], d[ed[:, 0]]); np.add.at(k_, ed[:, 0], 1.0); np.add.at(k_, ed[:, 1], 1.0); d[isnew] = (s_ / np.maximum(k_, 1))[isnew]
    for kn in Q.get('okeys', 'x_sing,x_surprised,u_mouth-open').split(','):
        if kn in bk: P = get(bk[kn].data, 'co', 3); P[:, 2] -= 0.001 * g('lu', 0) * float(Q.get('s_' + kn, 1.0)) * d; bk[kn].data.foreach_set('co', P.reshape(-1))
    print('OPEN27 lower-lip sides lowered: verts', int((d > 0.02).sum()), 'max mm', round(g('lu', 0) * d.max(), 2), 'half width mm', round(hw * 1000, 1))
bpy.ops.wm.save_mainfile()
for ob in bpy.data.objects: ob.select_set(ob.type in ('MESH', 'ARMATURE'))
bpy.ops.export_scene.gltf(filepath=f'{W}/build/{TAG}.glb', export_format='GLB', use_selection=True, export_yup=True, export_apply=False, export_morph=True, export_morph_normal=False, export_skins=True, export_animations=False, export_def_bones=False, export_image_format='AUTO', export_vertex_color='ACTIVE', export_all_vertex_colors=False)
print('OPEN27', TAG, 'done')

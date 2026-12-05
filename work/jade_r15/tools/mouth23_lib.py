# mouth23_lib.py : r22 open mouths. exec()'d by tools/mouth20_bl.py when it gets the arg lib=PATH.blend (unset = the MakeHuman teeth / tongue of m5, untouched).
# Replaces the mesh DATA of the Teeth and Tongue objects with the 'Jaw - Stylized' asset of the Blender Studio Human Base Meshes bundle v1.4.1
# (Julien Kaspar, CC0; asset metadata licence field 'CC0'; https://download.blender.org/demo/asset-bundles/human-base-meshes/): 14 + 14 blocky teeth, two gums, a tongue with real volume.
# Scaled to her drawn tooth band (central incisor ~7.5 mm: libs=0.66), placed by the same lip-anchor rules as mouth20_bl (upper edge `show` below the upper lip in the
# open keys and hidden above the parting when closed; lower set tucked under the lower lip; tongue tip behind the lower lip, top tilting up towards the back).
# uv.x = depth behind the part's front (paint_mouth falloff), uv.y = 0.5 tooth / 1.0 gum (paint_mouth gum_amount) ; tongue uv.y = across (groove).
LIB = A['lib']; LS = g('libs', 0.66); LLS = g('libls', 0.85); TS = g('libts', 0.5); TSZ = g('libtz', 0.8); TGAPL = g('libgap', 1.0)
with bpy.data.libraries.load(LIB, link=False) as (df, dt): dt.objects = [n for n in df.objects if n.startswith('Jaw - Stylized')]
jm = dt.objects[0].data; nj = len(jm.vertices); PJ = np.zeros(nj * 3); jm.vertices.foreach_get('co', PJ); PJ = PJ.reshape(-1, 3)
comps = islands(jm); gums = sorted([c for c in comps if len(c) > 600], key=lambda c: -PJ[c, 2].mean()); tng = [c for c in comps if 250 < len(c) <= 600][0]
teeth_c = [c for c in comps if len(c) <= 250]; upt = [c for c in teeth_c if PJ[c, 2].mean() > 0.038]; lot = [c for c in teeth_c if PJ[c, 2].mean() <= 0.038]
print('MOUTH23LIB comps', len(comps), 'upper teeth', len(upt), 'lower teeth', len(lot), 'gums', [len(c) for c in gums], 'tongue', len(tng))
def submesh(name, vsel):
    vsel = np.asarray(vsel); idx = np.full(nj, -1); idx[vsel] = np.arange(len(vsel)); faces = [[int(idx[v]) for v in p.vertices] for p in jm.polygons if idx[p.vertices[0]] >= 0]
    m = bpy.data.meshes.new(name); m.from_pydata([tuple(x) for x in PJ[vsel]], [], faces); m.update(); m.uv_layers.new(name='UVMap'); m.polygons.foreach_set('use_smooth', [True] * len(m.polygons)); return m
def swap(obname, m, key_pos, uvx, uvy):
    o = bpy.data.objects[obname]; old = o.data; names = [k.name for k in old.shape_keys.key_blocks]; mats = list(old.materials)
    o.shape_key_clear(); o.data = m
    for mt in mats: m.materials.append(mt)
    for vg in list(o.vertex_groups): o.vertex_groups.remove(vg)
    o.vertex_groups.new(name='Head').add(list(range(len(m.vertices))), 1.0, 'REPLACE')
    B0 = key_pos(names[0], 0.0); m.vertices.foreach_set('co', B0.reshape(-1))
    for kn in names:
        kb = o.shape_key_add(name=kn, from_mix=False); kb.data.foreach_set('co', (B0 if kn == names[0] else key_pos(kn, OPEN.get(kn, 0.0))).reshape(-1))
    lv = np.zeros(len(m.loops), np.int32); m.loops.foreach_get('vertex_index', lv); m.uv_layers[0].data.foreach_set('uv', np.stack([uvx(B0)[lv], uvy[lv]], 1).reshape(-1)); m.update(); return B0
# ---------------- teeth + gums
ui = np.concatenate(upt + [gums[0]]); li = np.concatenate(lot + [gums[1]]); vs = np.concatenate([ui, li]); Pt = PJ[vs].copy(); isu = np.arange(len(vs)) < len(ui)
isgum = np.concatenate([np.zeros(sum(len(c) for c in upt), bool), np.ones(len(gums[0]), bool), np.zeros(sum(len(c) for c in lot), bool), np.ones(len(gums[1]), bool)])
if TGAPL != 1.0:   # widen each tooth about its own centre along the arch tangent (closes dark gaps between rounded tooth corners)
    off = 0
    for grp in (upt, None, lot):
        if grp is None: off += len(gums[0]); continue
        for c in grp:
            sl = slice(off, off + len(c)); ctr = Pt[sl].mean(0); t2 = np.array([ctr[1] - 0.005, -ctr[0], 0.0]); t2 /= (np.linalg.norm(t2) + 1e-9)
            Pt[sl] += np.outer((Pt[sl] - ctr) @ t2, t2) * (TGAPL - 1.0); off += len(c)
inc_u = np.concatenate([np.nonzero(np.isin(vs, c))[0] for c in upt if abs(PJ[c, 0].mean()) < 0.012]); inc_l = np.concatenate([np.nonzero(np.isin(vs, c))[0] for c in lot if abs(PJ[c, 0].mean()) < 0.008])
_ze = Pt[inc_u, 2].min(); _hu = np.clip(Pt[isu, 2] - _ze, 0, None); Pt[isu, 1] += g('liblean', 0.35) * _hu; Pt[isu, 2] = _ze + (Pt[isu, 2] - _ze) * g('libuz', 0.8)   # upper set leans back above the cutting edge + is a little shorter: roots / gum stay behind the thin upper lip (a tooth root poked through the philtrum)
C0u = np.array([0.0, Pt[inc_u, 1].min(), Pt[inc_u, 2].min()]); C0l = np.array([0.0, Pt[inc_l, 1].min(), Pt[inc_l, 2].max()])
def teeth_pos(k, a):
    U, L = bpos(k, iU), bpos(k, iL); out = np.zeros_like(Pt)
    Cu = np.array([0.0, U[1] + BACK0 + (BACK1 - BACK0) * a, U[2] + HIDE + (-SHOW - HIDE) * a]); Cl = np.array([0.0, L[1] + g('lback', 0.016), L[2] - LOW])
    out[isu] = Cu + LS * (Pt[isu] - C0u); out[~isu] = Cl + LS * LLS * (Pt[~isu] - C0l); return out
mt = submesh('TeethLib', vs); B0 = swap('Teeth', mt, teeth_pos, lambda B: np.clip((B[:, 1] - B[isu, 1].min()) / g('tdepth', 0.022), 0, 1), np.where(isgum, 1.0, 0.5))
print('MOUTH23LIB teeth verts', len(vs), 'polys', len(mt.polygons), 'upper arch width mm', round(float(np.ptp(B0[isu, 0]) * 1000), 1), 'incisor edge z', round(float(B0[inc_u, 2].min()), 4))
# ---------------- tongue
Pg = PJ[tng].copy(); y0 = Pg[:, 1].min(); z0 = Pg[Pg[:, 1] < y0 + 0.012, 2].max(); T0 = np.array([0.0, y0, z0]); qg = Pg - T0; hw = np.abs(qg[:, 0]).max()
def tongue_pos(k, a):
    L = bpos(k, iL); C = np.array([0.0, L[1] + TY0 + (TY1 - TY0) * a, L[2] - TZ0 + (TZ0 - TZ1) * a])
    return C + np.stack([qg[:, 0] * TS * g('libtw', 1.0), qg[:, 1] * TS, qg[:, 2] * TS * TSZ + g('libtilt', 0.2) * a * qg[:, 1] * TS + g('libdome', 0.002) * (1 - (qg[:, 0] / hw) ** 2) * np.clip(qg[:, 2] / 0.01 + 1, 0, 1)], 1)
mg = submesh('TongueLib', tng); Bg = swap('Tongue', mg, tongue_pos, lambda B: np.clip((B[:, 1] - B[:, 1].min()) / g('gdepth', 0.03), 0, 1), 0.5 + 0.5 * qg[:, 0] / hw)
print('MOUTH23LIB tongue verts', len(tng), 'len mm', round(float(np.ptp(Bg[:, 1]) * 1000), 1), 'width mm', round(float(np.ptp(Bg[:, 0]) * 1000), 1))
for ob in list(dt.objects): bpy.data.objects.remove(ob)
bpy.ops.wm.save_mainfile()
for ob in bpy.data.objects: ob.select_set(ob.type in ('MESH', 'ARMATURE'))
bpy.ops.export_scene.gltf(filepath=f'{W}/build/{TAG}.glb', export_format='GLB', use_selection=True, export_yup=True, export_apply=False, export_morph=True, export_morph_normal=False, export_skins=True, export_animations=False, export_def_bones=False, export_image_format='AUTO')
print('MOUTH20BL', TAG, 'done (lib teeth / tongue)')

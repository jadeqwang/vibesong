# blender -b -P tools_d/prep_g.py -- MODEL [OUT]   (charlie_r1; adapted from work/max_r1/tools_d/prep_g.py)
# generated head d/gen/MODEL/model_glb.glb -> H frame (x lateral (+x = character's left), -y front, z up, metres) + per-vertex colour + texture
# Mapping: G world -> eval ortho px (d/eval_views.py, 768 px, ortho = bbox max * 1.05) -> turnaround head_front px via the d/ov.py front fit
# (d/eval/MODEL/scores_tex.json: scale, shift) -> H frame: px col 513.5 = midline x 0, px row 408 = z 1.4788, K = 0.000430 m/px
# (same frame constants as Jade r13d and Max r1, so the MH base / hair / Godot tooling carries over).
import bpy, numpy as np, json, sys
R = '/home/jade/Documents/vibesong/work/charlie_r1'
a = sys.argv[sys.argv.index('--') + 1:]; MODEL = a[0]; OUT = a[1] if len(a) > 1 else 'g_h'
sc = json.load(open(f'{R}/d/eval/{MODEL}/scores_tex.json'))['front']
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=f'{R}/d/gen/{MODEL}/model_glb.glb')
o = [x for x in bpy.context.scene.objects if x.type == 'MESH'][0]; m = o.data
n = len(m.vertices); co = np.zeros(n * 3); m.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
M = np.array(o.matrix_world); co = co @ M[:3, :3].T + M[:3, 3]
mn, mx = co.min(0), co.max(0); c = (mn + mx) / 2; size = (mx - mn).max(); ppu = 768 / (size * 1.05)
S = sc['scale']; gw = int(768 * S); OFF = ((1024 - gw) // 2 + sc['shift'][0], (1024 - gw) // 2 + sc['shift'][1])   # exactly ov.py place()
K = 0.000430; UM, VE, ZE = 513.5, 408.0, 1.4788
u = OFF[0] + (gw / 768) * (384 + (co[:, 0] - c[0]) * ppu); v = OFF[1] + (gw / 768) * (384 - (co[:, 2] - c[2]) * ppu)
H = np.zeros_like(co); H[:, 0] = (u - UM) * K; H[:, 2] = ZE - (v - VE) * K; H[:, 1] = (co[:, 1] - c[1]) * ppu * (gw / 768) * K
img = next(i for i in bpy.data.images if i.size[0] > 0); W, Hh = img.size; px = np.zeros(W * Hh * 4, dtype=np.float32); img.pixels.foreach_get(px); px = px.reshape(Hh, W, 4)
nl = len(m.loops); lv = np.zeros(nl, dtype=np.int32); m.loops.foreach_get('vertex_index', lv); uv = np.zeros(nl * 2); m.uv_layers[0].data.foreach_get('uv', uv); uv = uv.reshape(-1, 2)
vuv = np.zeros((n, 2)); vuv[lv] = uv
col = px[np.clip((vuv[:, 1] % 1.0 * Hh).astype(int), 0, Hh - 1), np.clip((vuv[:, 0] % 1.0 * W).astype(int), 0, W - 1), :3]
m.calc_loop_triangles(); nt = len(m.loop_triangles); tri = np.zeros(nt * 3, dtype=np.int32); m.loop_triangles.foreach_get('vertices', tri); tri = tri.reshape(-1, 3)
tl = np.zeros(nt * 3, dtype=np.int32); m.loop_triangles.foreach_get('loops', tl); tuv = uv[tl].reshape(-1, 3, 2)
np.savez_compressed(f'{R}/d/{OUT}.npz', v=H.astype(np.float32), tri=tri, col=col.astype(np.float32), tuv=tuv.astype(np.float32))
img.filepath_raw = f'{R}/d/{OUT}_tex.png'; img.file_format = 'PNG'; img.save()
# also a glb of G in the H frame (for eyeballing in any viewer)
nv = H.astype(float)
o.matrix_world.identity(); m.vertices.foreach_set('co', nv.reshape(-1)); m.update()
bpy.ops.export_scene.gltf(filepath=f'{R}/d/{OUT}.glb', export_format='GLB', use_selection=False)
print('G_H', MODEL, 'S', S, 'OFF', OFF, 'bbox', H.min(0).round(3), H.max(0).round(3), 'verts', n, 'tris', nt, 'tex', W, Hh)

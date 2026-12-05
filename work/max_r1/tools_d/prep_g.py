# blender -b -P tools_d/prep_g.py   : generated head (Hunyuan3D, d/gen/hy31_mv6) -> H frame (x lateral, -y front, z up, metres) + per-vertex colour
# Mapping: G world -> eval ortho px (d/eval_views.py) -> r2 head_front px (d/ov.py alignment) -> H frame (r2 px 513.5 = midline, row 408 = eye line z 1.4788, K m/px)
import bpy, numpy as np, json, sys
R = '/home/jade/Documents/vibesong/work/max_r1'
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=f'{R}/d/gen/hy31_mv6/model_glb.glb')
o = [x for x in bpy.context.scene.objects if x.type == 'MESH'][0]; m = o.data
n = len(m.vertices); co = np.zeros(n * 3); m.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
M = np.array(o.matrix_world); co = co @ M[:3, :3].T + M[:3, 3]
mn, mx = co.min(0), co.max(0); c = (mn + mx) / 2; size = (mx - mn).max(); ppu = 768 / (size * 1.05)
S = 1.472; OFF = (-53 - 0.6, -53 + 8 - 1.6)     # Max: ov.py front fit (scale 1.472, paste offset -53 + shift (0, 8)) and mediapipe residual (G features ~0.6 px right / 1.6 px low of the drawing)
K = 0.000430; UM, VE, ZE = 513.5, 408.0, 1.4788
u = OFF[0] + S * (384 + (co[:, 0] - c[0]) * ppu); v = OFF[1] + S * (384 - (co[:, 2] - c[2]) * ppu)
H = np.zeros_like(co); H[:, 0] = (u - UM) * K; H[:, 2] = ZE - (v - VE) * K; H[:, 1] = (co[:, 1] - c[1]) * ppu * S * K
# colours: sample base colour texture at each vertex (first loop's UV)
img = next(i for i in bpy.data.images if i.size[0] > 0); W, Hh = img.size; px = np.zeros(W * Hh * 4, dtype=np.float32); img.pixels.foreach_get(px); px = px.reshape(Hh, W, 4)
nl = len(m.loops); lv = np.zeros(nl, dtype=np.int32); m.loops.foreach_get('vertex_index', lv); uv = np.zeros(nl * 2); m.uv_layers[0].data.foreach_get('uv', uv); uv = uv.reshape(-1, 2)
vuv = np.zeros((n, 2)); vuv[lv] = uv
col = px[np.clip((vuv[:, 1] % 1.0 * Hh).astype(int), 0, Hh - 1), np.clip((vuv[:, 0] % 1.0 * W).astype(int), 0, W - 1), :3]
m.calc_loop_triangles(); nt = len(m.loop_triangles); tri = np.zeros(nt * 3, dtype=np.int32); m.loop_triangles.foreach_get('vertices', tri); tri = tri.reshape(-1, 3)
tl = np.zeros(nt * 3, dtype=np.int32); m.loop_triangles.foreach_get('loops', tl); tuv = uv[tl].reshape(-1, 3, 2)
np.savez_compressed(f'{R}/d/g_h.npz', v=H.astype(np.float32), tri=tri, col=col.astype(np.float32), tuv=tuv.astype(np.float32))
img.filepath_raw = f'{R}/d/g_tex.png'; img.file_format = 'PNG'; img.save()
print('G_H bbox', H.min(0).round(3), H.max(0).round(3), 'verts', n, 'tris', nt, 'tex', W, Hh, 'linear col mean', col.mean(0).round(3))

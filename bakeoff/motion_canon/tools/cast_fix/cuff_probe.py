import bpy, sys, numpy as np
from mathutils import Vector
a = sys.argv[sys.argv.index('--') + 1:]
bpy.ops.wm.open_mainfile(filepath=a[0])
arm = bpy.data.objects['Armature']; body = bpy.data.objects['body']; me = body.data
img = [n.image for n in me.materials[0].node_tree.nodes if n.type == 'TEX_IMAGE'][0]
W, H = img.size; px = np.array(img.pixels[:]).reshape(H, W, 4)
uv = me.uv_layers.active.data; vuv = np.zeros((len(me.vertices), 2))
for l in me.loops: vuv[l.vertex_index] = uv[l.index].uv
col = px[np.clip((vuv[:, 1] * H).astype(int), 0, H - 1), np.clip((vuv[:, 0] * W).astype(int), 0, W - 1), :3] * 255
P = np.array([v.co[:] for v in me.vertices]); vg = {g.index: g.name for g in body.vertex_groups}
for side in ('Left', 'Right'):
    hw = np.zeros(len(P)); fw = np.zeros(len(P))
    for v in me.vertices:
        for g in v.groups:
            n = vg[g.group]
            if n.startswith(side + 'Hand'): hw[v.index] += g.weight
            if n == side + 'ForeArm': fw[v.index] += g.weight
    b = arm.data.bones; E = np.array(b[side + 'ForeArm'].head_local); Wr = np.array(b[side + 'Hand'].head_local)
    ax = (Wr - E) / np.linalg.norm(Wr - E); s = (P - Wr) @ ax; rad = np.linalg.norm((P - Wr) - np.outer(s, ax), axis=1)
    m = ((hw + fw) > 0.3) & (rad < 0.07) & (s > -0.08) & (s < 0.03)
    r, g, bb = col[:, 0], col[:, 1], col[:, 2]; lum = (r + g + bb) / 3; skin = (r - bb > 18) & (lum > 90)
    print(side, 'wrist', Wr.round(3), 'axis', ax.round(3))
    for lo in np.arange(-0.08, 0.03, 0.005):
        k = m & (s >= lo) & (s < lo + 0.005)
        if k.sum(): print(f'  s {lo*100:+.1f}cm n {k.sum():4d} skin {skin[k].mean():.2f} hand_w {hw[k].mean():.2f} rad {rad[k].mean()*100:.1f} col {col[k].mean(0).round(0)}')

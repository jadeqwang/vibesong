# free_mocap: FBX (Mixamo / Rokoko / any armature) -> playthru-skel-v1 (character "fbx"), then playthru motion/skel2take.py with
# specs/mixamo_smplmap.json (or another map) -> take. Runs inside Blender 4.5 (FBX importer):
#   flock /tmp/vibesong-gpu.lock blender -b --factory-startup --python bakeoff/free_mocap/tools/fbx2skel.py -- IN.fbx OUT.skel.json [--fps 60]
#        [--from s --to s] [--action NAME]
# Skel joint = armature bone (name without a "mixamorig:" style prefix): position = bone head (world), rotation = bone world rotation
# relative to its REST world rotation (identity at rest, as skel2take expects), converted from Blender Z-up to Y-up (x, z, -y). Metres.
# Soles from the foot / toe bones at rest. Downloaded file: only read here (Blender's importer), nothing executed from it.
import bpy, sys, json, argparse
from mathutils import Matrix

argv = sys.argv[sys.argv.index('--') + 1:]
ap = argparse.ArgumentParser(); ap.add_argument('fbx'); ap.add_argument('out'); ap.add_argument('--fps', type=float, default=60.0)
ap.add_argument('--from', dest='a', type=float, default=None); ap.add_argument('--to', dest='b', type=float, default=None); ap.add_argument('--action', default=None)
A = ap.parse_args(argv)
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
bpy.ops.import_scene.fbx(filepath=A.fbx, automatic_bone_orientation=False)
arm = [o for o in sc.objects if o.type == 'ARMATURE'][0]
if A.action: arm.animation_data.action = bpy.data.actions[A.action]
act = arm.animation_data.action if arm.animation_data else None
src_fps = sc.render.fps / sc.render.fps_base
f0, f1 = (act.frame_range if act else (sc.frame_start, sc.frame_end))
C = Matrix(((1, 0, 0), (0, 0, 1), (0, -1, 0)))   # Blender (x, y, z) -> Y-up (x, z, -y)
short = lambda n: n.split(':')[-1].replace('mixamorig', '')
bones = [b for b in arm.pose.bones]; names = [short(b.name) for b in bones]
arm.data.pose_position = 'REST'; sc.frame_set(int(f0)); bpy.context.view_layer.update()
RW = {b.name: (arm.matrix_world @ b.matrix).to_3x3().normalized() for b in bones}
rest = {short(b.name): list(C @ (arm.matrix_world @ b.head)) for b in bones}
arm.data.pose_position = 'POSE'
low = min(v[1] for v in rest.values())
def sole(foot, toe):
    if foot not in rest: return None
    a = rest[foot]; t = rest.get(toe, a); h = a[1] - low
    return {'joint': foot, 'points': [[0, -h, -0.04], [0, -h, 0.0], [t[0] - a[0], -h, t[2] - a[2]]]}
step = src_fps / A.fps; frames = []; t = 0.0; fr = f0
while fr <= f1 + 1e-6:
    ts = (fr - f0) / src_fps
    if (A.a is None or ts >= A.a) and (A.b is None or ts <= A.b):
        sc.frame_set(int(fr), subframe=fr - int(fr)); row = []
        for b in bones:
            Mw = arm.matrix_world @ b.matrix; Rr = C @ (Mw.to_3x3().normalized() @ RW[b.name].transposed()) @ C.transposed(); p = C @ Mw.to_translation()
            M = Matrix.Identity(4); M.col[0][:3] = Rr.col[0]; M.col[1][:3] = Rr.col[1]; M.col[2][:3] = Rr.col[2]; M.col[3][:3] = p
            row += [round(M.col[c][r], 6) for c in range(4) for r in range(4)]   # column-major
        frames.append(row)
    fr += step
S = {'format': 'playthru-skel-v1', 'fps': A.fps, 't0': 0.0, 'units_per_m': 1.0, '_source': {'kind': 'fbx', 'file': A.fbx.split('/')[-1], 'action': act.name if act else None},
     'characters': {'fbx': {'joints': names, 'rest': rest, 'soles': {'L': sole('LeftFoot', 'LeftToeBase'), 'R': sole('RightFoot', 'RightToeBase')}, 'frames': frames}}}
json.dump(S, open(A.out, 'w')); print('FBX2SKEL', A.fbx.split('/')[-1], len(frames), 'frames, src fps', src_fps, 'height', round(max(v[1] for v in rest.values()) - low, 3))

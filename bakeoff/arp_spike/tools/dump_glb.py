# Evaluate a character glb's first animation in Blender, frame by frame -> npz (bvh2npz-compatible: names, pos [F][J][3] glTF Y-up m, fps)
# + tails + per-bone local twist (swing-twist about the bone axis of matrix_basis, deg) for the arms / forearms.
#   blender -b --python dump_glb.py -- IN.glb OUT.npz [NFRAMES]
import bpy, sys, numpy as np, math
argv = sys.argv[sys.argv.index('--') + 1:]
src, out = argv[0], argv[1]; NF = int(argv[2]) if len(argv) > 2 else None
for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
bpy.context.scene.render.fps = 60; bpy.context.scene.render.fps_base = 1.0
bpy.ops.import_scene.gltf(filepath=src)
arm = [o for o in bpy.context.scene.objects if o.type == 'ARMATURE'][0]
act = arm.animation_data.action if arm.animation_data and arm.animation_data.action else (bpy.data.actions[0] if bpy.data.actions else None)
if arm.animation_data is None: arm.animation_data_create()
if arm.animation_data.action is None and act: arm.animation_data.action = act
f0, f1 = [int(round(x)) for x in act.frame_range]
scn = bpy.context.scene; fps = scn.render.fps / scn.render.fps_base
names = [b.name for b in arm.pose.bones]
TW = ['LeftArm', 'RightArm', 'LeftForeArm', 'RightForeArm', 'LeftUpLeg', 'RightUpLeg']
frames = list(range(f0, f1 + 1))[:NF] if NF else list(range(f0, f1 + 1))
def g(v): return [v[0], v[2], -v[1]]   # Blender Z-up -> glTF Y-up
arm.data.pose_position = 'REST'; bpy.context.view_layer.update()
REST = [g(arm.matrix_world @ pb.head) for pb in arm.pose.bones] + [g(arm.matrix_world @ arm.pose.bones['HeadTop_End'].tail)]
arm.data.pose_position = 'POSE'; bpy.context.view_layer.update()
H = []; T = []; X = []; tw = []
for f in frames:
    scn.frame_set(f); M = arm.matrix_world
    H.append([g(M @ pb.head) for pb in arm.pose.bones]); T.append([g(M @ pb.tail) for pb in arm.pose.bones])
    X.append([g((M.to_3x3() @ pb.matrix.to_3x3()).col[0]) for pb in arm.pose.bones])   # bone local X axis in world (glTF)
    row = []
    for n in TW:
        pb = arm.pose.bones.get(n); q = pb.matrix_basis.to_quaternion()
        # twist about local Y (bone axis): q_twist = normalize(w, 0, y, 0)
        w, y = q.w, q.y; a = 2 * math.degrees(math.atan2(y, w)); a = (a + 180) % 360 - 180; row.append(a)
    tw.append(row)
np.savez(out, names=np.array(names), pos=np.array(H), tail=np.array(T), xaxis=np.array(X), fps=fps, twist=np.array(tw), twist_names=np.array(TW),
         frames=np.array(frames), rest=np.array(REST))
print('DUMP', src, len(frames), 'frames', f0, f1, 'fps', fps, 'action', act.name)

# Headless Auto-Rig Pro Remap: 100STYLE BVH window -> character glb (Mixamo names) -> glb with one animation.
#   blender -b --python arp_remap.py -- --char C.glb --bvh B.bvh --f0 5970 --f1 6210 --map bmap.json --out O.glb [--ikfeet] [--norest]
# Follows ARP's documented GUI workflow: Source/Target armature -> Build Bones List -> (our map) -> Auto Scale -> Redefine Rest Pose
# (Copy Bone Rest on the limb bones so the T-pose source matches the target's rest) -> Apply -> Re-Target -> export glTF.
import bpy, sys, json, argparse, os, math

argv = sys.argv[sys.argv.index('--') + 1:]
ap = argparse.ArgumentParser()
ap.add_argument('--char'); ap.add_argument('--bvh'); ap.add_argument('--f0', type=int); ap.add_argument('--f1', type=int)
ap.add_argument('--map'); ap.add_argument('--out'); ap.add_argument('--ikfeet', action='store_true')
ap.add_argument('--norest', action='store_true', help='skip Redefine Rest Pose (shows the raw T-pose -> rest mismatch)')
ap.add_argument('--bmap_out', default=None); ap.add_argument('--freeze', action='store_true', help='GUI default: Freeze Source Armature (apply rot/scale)'); ap.add_argument('--blend', default=None)
a = ap.parse_args(argv)
M = json.load(open(a.map))

import importlib
rm = importlib.import_module('bl_ext.user_default.auto_rig_pro.src.auto_rig_remap')

scn = bpy.context.scene
for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)

bpy.ops.import_scene.gltf(filepath=a.char)
tgt = [o for o in bpy.context.scene.objects if o.type == 'ARMATURE'][0]
bpy.ops.object.select_all(action='DESELECT')
bpy.ops.import_anim.bvh(filepath=a.bvh, global_scale=0.01, frame_start=0, use_fps_scale=False, update_scene_fps=True,
                        update_scene_duration=True, rotate_mode='NATIVE', axis_forward='-Z', axis_up='Y')
src = bpy.context.active_object; src.name = 'SRC'
scn.render.fps = 60; scn.render.fps_base = 1.0
print('ARP_SPIKE src', src.name, len(src.pose.bones), 'tgt', tgt.name, len(tgt.pose.bones))

bpy.context.view_layer.objects.active = tgt
scn.target_rig = tgt.name
scn.source_rig = src.name
print('ARP_SPIKE source_action', scn.source_action)

bpy.context.view_layer.objects.active = src
r = bpy.ops.arp.build_bones_list(); print('build_bones_list', r)
auto = {it.source_bone: it.name for it in scn.bones_map_v2}
print('ARP_SPIKE auto-detected map', auto)
for i, it in enumerate(scn.bones_map_v2):
    it.name = M['map'].get(it.source_bone, '')
    if it.source_bone == M['root']:
        scn.bones_map_index = i; it.set_as_root = True   # update callback keeps only the item at bones_map_index as root
    if a.ikfeet and it.source_bone in M.get('ik_feet', {}):
        it.ik = True; it.ik_world = True; it.ik_create_constraints = True
        it.ik_pole = ''
print('ARP_SPIKE map used', {it.source_bone: (it.name, it.set_as_root, it.ik) for it in scn.bones_map_v2 if it.name})
if a.bmap_out:
    rm._export_config(a.bmap_out); print('ARP_SPIKE wrote', a.bmap_out)

bpy.context.view_layer.objects.active = src
r = bpy.ops.arp.auto_scale(); print('auto_scale', r, 'src scale', tuple(src.scale))

if not a.norest:
    bpy.context.view_layer.objects.active = src
    r = bpy.ops.arp.redefine_rest_pose(preserve=True, rest_pose='REST'); print('redefine_rest_pose', r)
    bpy.ops.object.mode_set(mode='POSE')
    for pb in src.pose.bones: pb.bone.select = False
    # one bone at a time, root -> tip (copy_bone_rest damped-tracks each selected source bone onto its target bone direction)
    for bname in M['copy_rest']:
        pb = src.pose.bones.get(bname)
        if pb is None: continue
        for q in src.pose.bones: q.bone.select = False
        pb.bone.select = True; src.data.bones.active = pb.bone
        with bpy.context.temp_override(selected_pose_bones=[pb], active_pose_bone=pb):
            r = bpy.ops.arp.copy_bone_rest()
        bpy.context.view_layer.update()
    r = bpy.ops.arp.save_pose_rest(); print('save_pose_rest', r)
    off = scn.get('rest_transf_offset', {})
    print('ARP_SPIKE redefined rest', {k: (v[1], [round(x, 3) for x in v[2]], [round(x, 3) for x in v[3]]) for k, v in off.items()})

bpy.ops.object.mode_set(mode='OBJECT')
bpy.context.view_layer.objects.active = src
print('ARP_SPIKE src rot', tuple(src.rotation_euler), 'scale', tuple(src.scale), 'tgt rot', tuple(tgt.rotation_euler), tuple(tgt.scale))
r = bpy.ops.arp.retarget(frame_start=a.f0, frame_end=a.f1 - 1, interpolation_type='LINEAR', force_source_freeze=('YES' if a.freeze else 'NO')); print('retarget', r)
act = tgt.animation_data.action if tgt.animation_data else None
print('ARP_SPIKE target action', act.name if act else None, act.frame_range if act else None)
if a.blend: bpy.ops.wm.save_as_mainfile(filepath=a.blend)

# ARP puts the root at target-rest-hips + source hips location; a BVH whose Hips rest sits at the floor (100STYLE) => hips doubled
# (~1.65 m). In the GUI a user fixes this with the Interactive Tweaks root Z offset until the feet touch the floor; same here:
# one constant world-Z offset so the lowest toe over the clip sits at its rest height.
low = 1e9
for f in range(a.f0, a.f1, 4):
    scn.frame_set(f)
    for n in ('LeftToeBase', 'RightToeBase'): low = min(low, (tgt.matrix_world @ tgt.pose.bones[n].head).z)
rest_toe = min((tgt.matrix_world @ tgt.data.bones[n].head_local).z for n in ('LeftToeBase', 'RightToeBase'))
dz = rest_toe - low
hb = tgt.data.bones['Hips']; dl = hb.matrix_local.to_3x3().inverted() @ (tgt.matrix_world.to_3x3().inverted() @ __import__('mathutils').Vector((0, 0, dz)))
for fc in act.fcurves:
    if fc.data_path == 'pose.bones["Hips"].location':
        for kp in fc.keyframe_points:
            kp.co.y += dl[fc.array_index]; kp.handle_left.y += dl[fc.array_index]; kp.handle_right.y += dl[fc.array_index]
print('ARP_SPIKE root Z tweak', round(dz, 3), 'm')

# shift to frame 0, delete the source, export the character with the retargeted action
for fc in rm.get_fcurves(act) if hasattr(rm, 'get_fcurves') else act.fcurves:
    for kp in fc.keyframe_points:
        kp.co.x -= a.f0; kp.handle_left.x -= a.f0; kp.handle_right.x -= a.f0
act.name = 'arp'
scn.frame_start = 0; scn.frame_end = a.f1 - a.f0 - 1
bpy.data.objects.remove(src, do_unlink=True)
for ac in list(bpy.data.actions):   # only the retargeted clip goes out (Godot first_animation() takes the alphabetically first)
    if ac != act: bpy.data.actions.remove(ac)
for k in [k for k in tgt.keys() if k.startswith('arp_')]: del tgt[k]
for o in list(bpy.data.objects):
    if o.type == 'EMPTY' and o.name.endswith('_EMP'): bpy.data.objects.remove(o, do_unlink=True)
bpy.ops.object.select_all(action='DESELECT')
for o in scn.objects: o.select_set(True)
bpy.ops.export_scene.gltf(filepath=a.out, export_format='GLB', use_selection=True, export_animations=True,
                          export_animation_mode='ACTIONS', export_force_sampling=True, export_frame_range=True,
                          export_extras=True, export_yup=True)
print('ARP_SPIKE exported', a.out)

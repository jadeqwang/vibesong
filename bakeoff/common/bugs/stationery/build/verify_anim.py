# Deformation check of the stationery glbs under the existing dbb anims (Blender, CPU, no render):
#   blender -b --factory-startup --python verify_anim.py  -> ../out/anim_check.json
import bpy, os, sys, json, math, random
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__)); ST = os.path.dirname(HERE); ROOT = os.path.abspath(os.path.join(ST, '../../../..'))
PAIRS = {'pin': 'ladybug', 'clip': 'beetle', 'nib': 'moth', 'link': 'caterpillar', 'bulb': 'firefly'}
def fcurves_of(act):
    try: return list(act.fcurves)
    except Exception: pass
    out = []
    for L in act.layers:
        for s in L.strips:
            for sl in act.slots: out += list(s.channelbag(sl).fcurves)
    return out
def load(name, proxy, clip, mute):
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.context.scene.render.fps = 60
    bpy.ops.import_scene.gltf(filepath=os.path.join(ST, name + '.glb'))
    arm = [o for o in bpy.data.objects if o.type == 'ARMATURE'][0]; meshes = [o for o in bpy.data.objects if o.type == 'MESH' and o.find_armature() is not None]
    before = set(bpy.data.objects); ab = set(bpy.data.actions)
    bpy.ops.import_scene.gltf(filepath=os.path.join(ROOT, 'bakeoff/act3_cast/anim/dbb_%s_%s.glb' % (proxy, clip)))
    for o in [o for o in bpy.data.objects if o not in before]: bpy.data.objects.remove(o, do_unlink=True)
    act = [a for a in bpy.data.actions if a not in ab][0]
    if mute:
        for fc in fcurves_of(act):
            if fc.data_path in ('pose.bones["Neck"].rotation_quaternion', 'pose.bones["Head"].rotation_quaternion'): fc.mute = True
    arm.animation_data_create(); arm.animation_data.action = act
    try:
        if arm.animation_data.action_slot is None: arm.animation_data.action_slot = act.slots[0]
    except Exception: pass
    return arm, meshes, act
def snap(meshes):
    dg = bpy.context.evaluated_depsgraph_get(); out = {}
    for o in meshes:
        e = o.evaluated_get(dg); me = e.to_mesh(); out[o.name] = [e.matrix_world @ v.co for v in me.vertices]; e.to_mesh_clear()
    return out
def centroid(ps): return sum(ps, Vector()) / len(ps)
res = {}
for name, proxy in PAIRS.items():
    for suf in ('', '_drawer'):
        for clip in ('ab', 'd'):
            for mute in (True, False):
                arm, meshes, act = load(name + suf, proxy, clip, mute)
                bpy.context.scene.frame_set(0); bpy.context.scene.frame_set(int(act.frame_range[0]))
                arm.data.pose_position = 'REST'; bpy.context.view_layer.update(); rest = snap(meshes); arm.data.pose_position = 'POSE'
                edges = {o.name: [(e.vertices[0], e.vertices[1]) for e in o.data.edges] for o in meshes}
                rigid = {}
                for o in meshes:   # vertices 100% on Spine2 (the rigid hero object)
                    gi = o.vertex_groups.get('Spine2')
                    if gi is None: continue
                    vs = [v.index for v in o.data.vertices if any(g.group == gi.index and g.weight > 0.999 for g in v.groups)]
                    if len(vs) > 50: random.seed(1); rigid[o.name] = [tuple(random.sample(vs, 2)) for _ in range(300)]
                f0, f1 = act.frame_range; frames = [int(round(f0 + (f1 - f0) * k / 9)) for k in range(10)]
                worst = dict(stretch_max=0, stretch_p99=0, rigid_shear_mm=0, pupil_off_R=0, min_y=9, max_bbox=0, stretch_obj='')
                for f in frames:
                    bpy.context.scene.frame_set(f); cur = snap(meshes)
                    for o in meshes:
                        rs = []
                        for a, b in edges[o.name]:
                            l0 = (rest[o.name][a] - rest[o.name][b]).length; l1 = (cur[o.name][a] - cur[o.name][b]).length
                            if l0 > 1e-5: rs.append(l1 / l0)
                            dl = abs(l1 - l0) * 1000
                            if dl > worst.get('edge_dl_mm_max', 0): worst['edge_dl_mm_max'] = dl; worst['edge_dl_where'] = '%s:%s' % (o.name, ','.join(sorted(set(o.vertex_groups[g.group].name for g in o.data.vertices[a].groups if g.weight > 0.2))))
                        rs.sort()
                        if rs and rs[-1] > worst['stretch_max']: worst['stretch_max'] = rs[-1]; worst['stretch_obj'] = o.name
                        if rs: worst['stretch_p99'] = max(worst['stretch_p99'], rs[int(0.99 * (len(rs) - 1))])
                        for a, b in rigid.get(o.name, []):
                            d = abs((cur[o.name][a] - cur[o.name][b]).length - (rest[o.name][a] - rest[o.name][b]).length) * 1000
                            worst['rigid_shear_mm'] = max(worst['rigid_shear_mm'], d)
                        worst['min_y'] = min(worst['min_y'], min(p.z for p in cur[o.name]))
                    hips = arm.matrix_world @ arm.pose.bones['Hips'].head
                    worst['max_bbox'] = max(worst['max_bbox'], max((p - hips).length for o in meshes for p in cur[o.name]))
                    Mr = (arm.matrix_world @ arm.data.bones['Spine2'].matrix_local).inverted(); Mp = (arm.matrix_world @ arm.pose.bones['Spine2'].matrix).inverted()
                    for S in ('L', 'R'):
                        if 'eye_' + S in cur and 'pupil_' + S in cur:
                            # pupil drift measured in the body (Spine2) frame, in units of the eye radius
                            e0 = centroid(rest['eye_' + S]); R = max((p - e0).length for p in rest['eye_' + S])
                            d = (Mp @ centroid(cur['pupil_' + S])) - (Mr @ centroid(rest['pupil_' + S]))
                            worst['pupil_off_R'] = max(worst['pupil_off_R'], d.length / R)
                    # shoes stay on the wire: leg-tube end (Foot-weighted wire verts) vs shoe, in the Foot frame
                    for o in meshes:
                        for side in ('Left', 'Right'):
                            gi = o.vertex_groups.get(side + 'Foot')
                            if gi is None: continue
                            Mfr = (arm.matrix_world @ arm.data.bones[side + 'Foot'].matrix_local).inverted(); Mfp = (arm.matrix_world @ arm.pose.bones[side + 'Foot'].matrix).inverted()
                            ids = [v.index for v in o.data.vertices if any(g.group == gi.index and g.weight > 0.98 for g in v.groups)][::5]
                            dd = max(((Mfp @ cur[o.name][i]) - (Mfr @ rest[o.name][i])).length for i in ids) * 1000 if ids else 0
                            worst['foot_drift_mm'] = max(worst.get('foot_drift_mm', 0), dd)
                key = '%s%s/%s/%s' % (name, suf, clip, 'muted' if mute else 'raw')
                res[key] = {k: (round(v, 4) if isinstance(v, float) else v) for k, v in worst.items()}
                print('[anim]', key, res[key])
json.dump(res, open(os.path.join(ST, 'out', 'anim_check.json'), 'w'), indent=1)

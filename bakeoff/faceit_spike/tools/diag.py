import bpy, numpy as np
h = bpy.data.objects['Head']
print('MODS', [(m.type, getattr(m,'object',None) and m.object.name, m.show_viewport) for m in h.modifiers])
gs = [g for g in h.vertex_groups if g.name.startswith('DEF')]
tot = np.zeros(len(gs))
for v in h.data.vertices:
    for g in v.groups:
        n = h.vertex_groups[g.group].name
        if n.startswith('DEF'): tot[[x.name for x in gs].index(n)] += g.weight
print('DEF weight sums nonzero', int((tot>0).sum()), 'of', len(gs), 'total', tot.sum())
rig = bpy.data.objects.get('FaceitRig')
if rig:
    a = rig.animation_data.action if rig.animation_data else None
    print('RIG action', a and a.name, a and a.frame_range[:], 'scale', tuple(rig.scale))
    for act in bpy.data.actions: print('ACTION', act.name, act.frame_range[:], len(act.fcurves) if hasattr(act,'fcurves') else '?')
sk = h.data.shape_keys
if sk:
    b = np.array([v.co for v in sk.key_blocks[0].data])
    for k in sk.key_blocks[1:6]:
        d = np.array([v.co for v in k.data]) - b; print('SK', k.name, float(np.abs(d).max()))
print('expr list', len(bpy.context.scene.faceit_expression_list))

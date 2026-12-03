import bpy, numpy as np
h = bpy.data.objects['Head']; sk=h.data.shape_keys
print('use_relative', sk.use_relative, 'ref', sk.reference_key.name, 'anim', sk.animation_data and sk.animation_data.action)
k = sk.key_blocks['eyeBlinkLeft']; print('mute', k.mute, 'rel', k.relative_key.name, 'min/max', k.slider_min, k.slider_max, 'drv', sk.animation_data and len(sk.animation_data.drivers))
dg = bpy.context.evaluated_depsgraph_get()
def ev():
    e = h.evaluated_get(dg); return np.array([v.co for v in e.data.vertices])
a = ev(); k.value = 1; dg.update(); b = ev(); print('eval delta', np.abs(b-a).max(), 'value now', k.value)
for o in bpy.data.objects: print('OBJ', o.name, o.type, o.hide_render, o.visible_get())

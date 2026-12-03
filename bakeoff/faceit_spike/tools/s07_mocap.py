"""s07_mocap.py: headless test of Faceit's ARKit mocap import (Live Link Face CSV; same MocapImporterBase as Audio2Face JSON)."""
import bpy, sys, traceback
CSV = sys.argv[sys.argv.index('--') + 1]
h = bpy.data.objects['Head']
for o in bpy.data.objects:
    if o.type == 'MESH' and o.data.shape_keys and o.data.shape_keys.animation_data: o.data.shape_keys.animation_data.action = None
for op, kw in [('init_retargeting', {}), ('load_live_link_face_csv_file', {'filepath': CSV}), ('import_epic_mocap', {})]:
    try: print('STEP', op, getattr(bpy.ops.faceit, op)('EXEC_DEFAULT', **kw))
    except Exception as e: print('STEP', op, 'FAIL', repr(e)[:300]); traceback.print_exc()
sc = bpy.context.scene
print('retarget shapes', len(sc.faceit_arkit_retarget_shapes))
ad = h.data.shape_keys.animation_data
a = ad and ad.action
print('ACTION', a and a.name, a and a.frame_range[:])
if a:
    for fr in (1, 8, 15):
        sc.frame_set(fr); print('frame', fr, 'jawOpen', round(h.data.shape_keys.key_blocks['jawOpen'].value, 3), 'blinkL', round(h.data.shape_keys.key_blocks['eyeBlinkLeft'].value, 3))

# swaptex_o4.py (Opus cover 4): blender -b build/SRC.blend -P tools/swaptex_o4.py -- TAG [skintex=TAG2 (build/TAG2_tex_final.png)] [eyetex=path] [nosetex=path] [liptex=path]
import bpy, sys, pathlib
root = pathlib.Path('/home/jade/Documents/vibesong/work/charlie_r1')
argv = sys.argv[sys.argv.index('--') + 1:]; out = argv[0]; o = dict(a.split('=') for a in argv[1:])
def setimg(mname, path):
    mt = bpy.data.materials[mname]; nd = next(n for n in mt.node_tree.nodes if n.type == 'TEX_IMAGE'); im = bpy.data.images.load(str(root / path)); im.pack(); nd.image = im; print('SWAPTEX', mname, path, flush=True)
if 'skintex' in o: setimg('JadeSkinPaint', f"build/{o['skintex']}_tex_final.png")
if 'eyetex' in o: setimg('JadeEyePaint', o['eyetex'])
if 'nosetex' in o: setimg('JadeSkinPaint_Nose', o['nosetex'])
if 'liptex' in o: setimg('JadeSkinPaint_Lip', o['liptex'])
bpy.ops.wm.save_as_mainfile(filepath=str(root / f'build/{out}.blend'))
bpy.ops.export_scene.gltf(filepath=str(root / f'build/{out}.glb'), export_morph=True, export_morph_normal=False,
                          export_animations=False, export_skins=True, export_def_bones=False)

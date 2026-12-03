"""uvdump.py -- blender -b -P uvdump.py -- in.glb out.json : UV triangles + 3D centroid of the head-front faces (rest pose)."""
import bpy, bmesh, sys, json
a=sys.argv[sys.argv.index('--')+1:]
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=a[0])
body=[o for o in bpy.data.objects if o.type=='MESH' and not o.name.startswith('Ico')][0]
bm=bmesh.new(); bm.from_mesh(body.data); uvl=bm.loops.layers.uv.active
F=[]
for f in bm.faces:
    c=f.calc_center_median()
    if c.z>1.38 and c.y<-0.03 and abs(c.x)<0.09 and c.z<1.56:
        F.append({'uv':[[round(l[uvl].uv.x,5),round(l[uvl].uv.y,5)] for l in f.loops],'c':[round(c.x,4),round(c.y,4),round(c.z,4)],'m':f.material_index})
json.dump(F,open(a[1],'w')); print('N',len(F))

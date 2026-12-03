import bpy
bpy.ops.import_scene.gltf(filepath="/home/jade/Documents/vibesong/bakeoff/common/characters/jade_down.glb")
me=bpy.data.objects['body'].data
f=[v.co for v in me.vertices if 1.40<v.co.z<1.44 and abs(v.co.x)<0.01]
print("YR",min(v.y for v in f),max(v.y for v in f))

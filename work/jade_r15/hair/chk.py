import bpy
me=bpy.data.objects['JadeHair'].data
print('CHK custom normals',me.has_custom_normals,[a.name for a in me.attributes], 'smooth',sum(p.use_smooth for p in me.polygons),len(me.polygons))

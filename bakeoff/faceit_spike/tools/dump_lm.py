import bpy, json
fp = bpy.utils.user_resource('EXTENSIONS')+'/user_default/faceit/resources/FaceitLandmarks.blend'
with bpy.data.libraries.load(fp) as (a,b): b.objects=a.objects
out={}
for o in b.objects:
    if o.type=='MESH':
        out[o.name]={'loc':list(o.location),'scale':list(o.scale),'dims':list(o.dimensions),
          'verts':[list(v.co) for v in o.data.vertices],'edges':[list(e.vertices) for e in o.data.edges],
          'vgroups':[g.name for g in o.vertex_groups],
          'vg':{g.name:[v.index for v in o.data.vertices if any(x.group==g.index for x in v.groups)] for g in o.vertex_groups}}
json.dump(out,open('out/lm_template.json','w'),indent=0)
print({k:len(v['verts']) for k,v in out.items()})

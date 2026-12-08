p='viewer.gd'; s=open(p).read()
assert '_hf_hair_shadow' not in s
s=s.replace("\t_build_materials()\n","\t_build_materials()\n\tif OS.get_environment(\"HF_HAIRSHADOW\") == \"1\": _hf_hair_shadow()\n",1)
s+='''
# hairfix experiment (copy only): shadow-only twin of the hair with an alpha-scissor variant of its shader
func _hf_hair_shadow():
	for mi in meshes.duplicate():
		if not mi.name.contains("Hair"): continue
		for s in mi.mesh.get_surface_count():
			var m := mi.get_surface_override_material(s) as ShaderMaterial
			if m == null: continue
			var v := Shader.new()
			var code: String = m.shader.code
			code = code.replace("alpha_to_coverage", "").replace("ALPHA = 0.5 + (pow(A, 0.6) - 0.5) * 0.0001;", "ALPHA = A;").replace("ALPHA_ANTIALIASING_EDGE = 0.5;", "").replace("ALPHA_SCISSOR_THRESHOLD = 0.0;", "ALPHA_SCISSOR_THRESHOLD = 0.5;")
			v.code = code
			var hm := ShaderMaterial.new(); hm.shader = v
			var d: MeshInstance3D = mi.duplicate()
			mi.get_parent().add_child(d)
			d.set_surface_override_material(s, hm)
			d.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
			mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			var src := mi.mesh.surface_get_material(s)
			var bp := {}
			for u in m.shader.get_shader_uniform_list(): bp[u["name"]] = m.get_shader_parameter(u["name"])
			mats.append([hm, "hair", src.resource_name if src else "", bp])
			print("hf: shadow twin for ", mi.name)
'''
open(p,'w').write(s)

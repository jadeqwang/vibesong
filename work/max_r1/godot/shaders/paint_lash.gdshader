shader_type spatial;
render_mode unshaded, cull_disabled, blend_mix, depth_draw_never;
// r17 authored eye cards: RGBA cut from the turnaround, unlit, alpha-blended over skin and eye.
// Each card's vertex normal is the direction it was drawn from. Front cards (u in 0..1) fade out as the camera goes side-on;
// side-eye cards (u in 1..2: the drawn profile eye, the usual anime-game camera-angle cheat) show only within ~30 degrees of pure profile.
uniform sampler2D albedo_tex : source_color, filter_linear_mipmap, repeat_disable;
varying float fade;
varying flat float side;
void vertex() {
	float d = dot(normalize(MODEL_NORMAL_MATRIX * NORMAL), normalize(INV_VIEW_MATRIX[2].xyz));   // camera +z = towards the viewer (CAMERA_DIRECTION_WORLD has the opposite sign with this ortho camera)
	side = step(1.0, UV.x);
	fade = mix(smoothstep(0.30, 0.50, d), smoothstep(0.80, 0.93, d), side);
}
void fragment() { vec4 t = texture(albedo_tex, vec2(UV.x - side, UV.y)); ALBEDO = t.rgb; ALPHA = t.a * fade; }

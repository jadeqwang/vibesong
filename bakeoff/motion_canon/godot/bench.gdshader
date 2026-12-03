shader_type spatial;
// neutral floor: 0.5 m checker + 1 m lines, so foot slide reads against the ground
uniform vec3 c0 = vec3(0.40, 0.42, 0.40);
uniform vec3 c1 = vec3(0.33, 0.35, 0.34);
varying vec3 wp;
void vertex() { wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
void fragment() {
	vec2 g = floor(wp.xz / 0.5);
	float ch = mod(g.x + g.y, 2.0);
	vec2 f = abs(fract(wp.xz) - 0.5);
	float line = 1.0 - smoothstep(0.485, 0.495, max(f.x, f.y));
	vec3 col = mix(c0, c1, ch);
	col = mix(col * 0.75, col, line);
	ALBEDO = col; ROUGHNESS = 1.0; SPECULAR = 0.1;
}

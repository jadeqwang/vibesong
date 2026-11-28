shader_type canvas_item;
render_mode blend_add, unshaded;
// motion blur: adds 1/N of this sub-frame's HDR image (+ its Unreal bloom) into the accumulation viewport (cleared at sub-frame 0)
uniform sampler2D u_src : filter_nearest;
uniform sampler2D u_bloom : filter_linear;
uniform float u_inv_n = 0.125;
void fragment(){ vec3 c = texture(u_src, UV).rgb + texture(u_bloom, UV).rgb; c = clamp(c, vec3(0.0), vec3(64.0)); COLOR = vec4(c * u_inv_n, 1.0); }

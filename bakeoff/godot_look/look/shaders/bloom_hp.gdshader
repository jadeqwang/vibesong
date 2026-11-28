shader_type canvas_item;
render_mode unshaded, blend_disabled;
// three UnrealBloomPass: LuminosityHighPassShader (threshold, smoothWidth 0.01, default colour black)
uniform sampler2D u_src : filter_linear;
uniform float u_th = 1.2;
void fragment(){ vec3 c = texture(u_src, UV).rgb; float l = dot(c, vec3(0.2126, 0.7152, 0.0722));
  COLOR = vec4(c * smoothstep(u_th, u_th + 0.01, l), 1.0); }

shader_type spatial;
render_mode unshaded,cull_back,depth_draw_opaque;
varying vec3 coord;
void vertex(){ coord = VERTEX; }
void fragment(){ ALBEDO = clamp((coord-vec3(-.18,1.34,-.18))/vec3(.36,.31,.36),vec3(0),vec3(1)); }

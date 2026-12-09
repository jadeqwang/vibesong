shader_type spatial;
render_mode unshaded, cull_back, depth_draw_opaque;
uniform int phase=0;
float selected(int bin, ivec2 cell) {
    return float(bin == cell.x || bin == cell.y + 16);
}
void fragment() {
    ivec2 cell=ivec2(clamp(floor(UV*16.0),vec2(0.0),vec2(15.0)));
    int i=3*(phase-1);
    if (phase==0) { ALBEDO=vec3(0.0); }
    else { ALBEDO=vec3(selected(i,cell),selected(i+1,cell),selected(i+2,cell)); }
}

shader_type spatial;
render_mode unshaded, cull_back, depth_draw_opaque;
uniform int phase=0;
float code(int bit, ivec2 cell) {
    int v = bit < 5 ? cell.x : cell.y;
    return float((v >> (bit % 5)) & 1);
}
void fragment() {
    ivec2 cell=ivec2(clamp(floor(UV*32.0),vec2(0.0),vec2(31.0)));
    int bit=3*(phase-2);
    if (phase<2) { ALBEDO=vec3(float(phase)); }
    else { ALBEDO=vec3(code(bit,cell),code(bit+1,cell),code(bit+2,cell)); }
}

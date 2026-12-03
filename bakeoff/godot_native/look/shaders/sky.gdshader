shader_type sky;
// background = the engine's sky sphere; radiance (ambient + reflections) = the engine's PMREM env (src/env.js makeEnvironment)
// plus the HemisphereLight folded in as a two-tone radiance (irradiance of a two-tone sphere = three's hemisphere formula):
//   Godot ignores ambient_light_energy for the sky part (sky_contribution 1), so environmentIntensity is applied here.
#include "res://look/shaders/sky_common.gdshaderinc"
uniform vec3 u_hemi_sky = vec3(0.42, 0.56, 1.0);
uniform vec3 u_hemi_ground = vec3(0.64, 0.52, 0.42);
uniform float u_hemi_i = 0.3;
uniform float u_env_int = 0.55;
uniform float u_env_time = 0.0;
void sky(){
  vec3 d = normalize(EYEDIR);
  if (AT_CUBEMAP_PASS) {
    vec3 c = skyColor(d, false); if (d.y < 0.0) c = mix(vec3(0.20,0.19,0.14), c, exp(d.y*30.0));
    c += vec3(12.0,7.0,3.0) * pow(max(dot(d, g_sun_dir),0.0), 400.0);
    // (v2look) engine env.js (v4) guard: one non-finite sky texel (pow of a slightly negative base where dh = -sh) poisons the whole
    // radiance map; in Godot the IBL AND the hemi folded in below then contribute nothing (Room 2, verse 2: sun azimuth ~-12 deg)
    if (any(isnan(c)) || any(isinf(c))) c = vec3(0.0);
    COLOR = c * u_env_int + (d.y >= 0.0 ? u_hemi_sky : u_hemi_ground) * u_hemi_i / PI;
  } else {
    COLOR = skyColor(d, true);
  }
}

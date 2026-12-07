"""Apply the xcc proxy-hide hook to a viewer.gd copy (idempotent). Look key:
  "xcc_hide": {"<material name>": "<abs path to mask png>" | "all"}
Surfaces with that material get the same shader + params, swapped for its xcc_mask_ twin (discard where mask is white)."""
import sys
p = sys.argv[1]; s = open(p).read()
if 'xcc_hide' in s: sys.exit(0)
anchor = '\t\t\tvar bp := {}\n'
hook = ('\t\t\tif L.has("xcc_hide") and L["xcc_hide"].has(n):   # xcc: load-time proxy hide under the garments\n'
        '\t\t\t\tvar sp: String = m.shader.resource_path\n'
        '\t\t\t\tm.shader = load(sp.get_base_dir() + "/xcc_mask_" + sp.get_file())\n'
        '\t\t\t\tvar hv = L["xcc_hide"][n]\n'
        '\t\t\t\tif str(hv) == "all": m.set_shader_parameter("xcc_hide_all", true)\n'
        '\t\t\t\telse: m.set_shader_parameter("xcc_hide_mask", _tex_from_file(str(hv)))\n')
assert s.count(anchor) == 1, 'anchor not unique'
s = s.replace(anchor, hook + anchor)
open(p, 'w').write(s)

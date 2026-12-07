"""compose.py: guides/VIEW_guide.png = head pass + bun/pencil pass (shifted by proxy.json view_shift_px for the 3/4 views)."""
import json, os
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); J = json.load(open(HERE + "/proxy.json"))
for v in J["views"]:
    h = Image.open(f"{HERE}/guides/_{v}_head.png").convert("RGBA"); o = Image.open(f"{HERE}/guides/_{v}_obj.png").convert("RGBA")
    dx, dy = J.get("view_shift_px", {}).get(v, (0, 0))
    h.alpha_composite(o, (int(dx), int(dy)) if dx >= 0 and dy >= 0 else (0, 0)) if (dx >= 0 and dy >= 0) else None
    if dx < 0 or dy < 0:
        t = Image.new("RGBA", h.size, (0, 0, 0, 0)); t.paste(o, (int(dx), int(dy)), o); h.alpha_composite(t)
    h.convert("RGB").save(f"{HERE}/guides/{v}_guide.png")

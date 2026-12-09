"""Side-swapped A/drawing/B comparisons with hidden identical-pair controls."""

from pathlib import Path
import random, json, sys
import cv2, numpy as np
from PIL import Image, ImageOps, ImageDraw
from am_review import guitar, font
from am_standing import registered, art


def rgb(a):
    return Image.fromarray(cv2.cvtColor(a, cv2.COLOR_BGR2RGB))


def deck(tag):
    old = Path("../opus_max4/audit/om42a/basebody")
    new = Path("audit") / tag / "basebody"
    oldg = Path("../astra_max5/audit/am60/match")
    newg = Path("audit") / (tag + "g") / "match"
    rows = []
    for (v, d, a, m, _), (_, _, b, _, _) in zip(registered(old), registered(new)):
        center = int(np.mean(np.where(d[282])[0][[0, -1]]))
        for kind, y, h, w in [("figure", 15, 963, 410), ("shoulder", 225, 250, 313)]:
            box = np.s_[y : y + h, center - w // 2 : center + w // 2]
            rows.append((v + " " + kind, rgb(a[box]), rgb(art[box]), rgb(b[box])))
    for kind, mode in [("figure", "full"), ("shoulder", "torso")]:
        a = guitar(oldg, mode)
        b = guitar(newg, mode)
        for v, (ref, im) in a.items():
            ims = [im, ref, b[v][1]]
            if mode == "torso":
                ims = [
                    img.crop(
                        (25, (40 if i == 1 else 52), 208, (266 if i == 1 else 278))
                    )
                    for i, img in enumerate(ims)
                ]
            rows.append(("guitar " + v + " " + kind, *ims))
    for n in (3, 9):
        _, a, r, b = rows[n]
        rows.append(("repeat", b, r, b))
    random.Random(7021).shuffle(rows)
    key = {}
    order = list(range(14))
    random.Random(1707).shuffle(order)
    for rid, swap in [("r1", False), ("r2", True)]:
        dest = Path("blind") / tag / rid
        dest.mkdir(parents=True, exist_ok=True)
        key[rid] = {}
        for i, (v, a, r, b) in enumerate(rows):
            flip = swap ^ (order[i] % 2 == 0)
            full = r.height > 600
            size = (320, 600) if full else (494, 355)
            panel = Image.new("RGB", (3 * (size[0] + 10) + 10, size[1] + 50), "#f8f7f4")
            draw = ImageDraw.Draw(panel)
            for j, (label, img) in enumerate(
                zip(["A", "Drawing", "B"], [b, r, a] if flip else [a, r, b])
            ):
                area = ImageOps.contain(img, size, Image.Resampling.LANCZOS)
                x = 10 + j * (size[0] + 10)
                panel.paste(
                    area,
                    (
                        x + (size[0] - area.width) // 2,
                        44 + (size[1] - area.height) // 2,
                    ),
                )
                draw.text((x + 3, 9), label, font=font(20, True), fill="#233636")
            fn = f"plate_{i + 1:02d}.png"
            panel.save(dest / fn)
            if v == "repeat":
                decoded = Image.open(dest / fn)

                def pixels(col):
                    x = 10 + col * (size[0] + 10)
                    return decoded.crop((x, 44, x + size[0], 44 + size[1])).tobytes()

                assert pixels(0) == pixels(2)
            key[rid][fn] = dict(
                view=v,
                A="same" if v == "repeat" else ("new" if flip else "before"),
                B="same" if v == "repeat" else ("before" if flip else "new"),
            )
    Path(f"audit/{tag}_key.json").write_text(json.dumps(key, indent=1))


def sheet(tag):
    from am_review import sheet_base, bg, txt, rule

    pg = sheet_base(tag, tag + "g")
    out = Image.new("RGB", (2176, 2995), bg)
    out.paste(pg)
    draw = ImageDraw.Draw(out)
    txt(draw, (32, 2075), "Standing shirt  /  shoulder and sleeve", 33, True)
    for i, (v, d, im, m, _) in enumerate(registered(Path("audit") / tag / "basebody")):
        cx = int(np.mean(np.flatnonzero(d[282])[[0, -1]]))
        x = 32 + (i % 2) * 1067
        y = 2140 + (i // 2) * 415
        txt(
            draw,
            (x, y),
            {"q34": "Three-quarter", "side": "Profile"}.get(v, v.title()),
            26,
            True,
        )
        crop = np.s_[222:468, cx - 156 : cx + 156]
        for j, (label, a) in enumerate([("Drawing", art), (tag, im)]):
            xx = x + j * 510
            txt(draw, (xx, y + 35), label, 19)
            out.paste(
                rgb(a[crop]).resize((440, 347), Image.Resampling.LANCZOS), (xx, y + 55)
            )
    out.save("am_jade_sheet.jpg", quality=95, subsampling=0, optimize=True)


if __name__ == "__main__":
    deck(sys.argv[1])
    sheet(sys.argv[1])

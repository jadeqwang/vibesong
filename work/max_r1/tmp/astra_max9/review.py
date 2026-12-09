"""Approved drawings and both exact exports, with reversed blind panels and decoded controls."""

import json, random, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageOps
from am_standing import registered, art
from am_review import guitar, font, sheet_base, artg
import numpy as np

R = Image.Resampling.LANCZOS
paper = "#f5f3ee"
ink = "#263438"
audit = Path("audit")
before = "eyes_am70"
after = sys.argv[1] if len(sys.argv) > 1 else "am90"


def load(tag, mode, file):
    return Image.open(audit / tag / mode / (file + ".png")).convert("RGB")


def drawcrop(arr, x, y, w, h):
    return arr.crop((x - w // 2, y - h // 2, x + w // 2, y + h // 2))


def rows():
    sheets = []
    for (v, d, a, m, _), (_, _, b, _, _) in zip(
        registered(audit / before / "basebody"), registered(audit / after / "basebody")
    ):
        x = int(np.mean(np.where(d[282])[0][[0, -1]]))
        label = {"q34": "Three-quarter", "side": "Profile"}.get(v, v.title())
        shots = [Image.fromarray(i[:, :, ::-1]) for i in [a, art, b]]
        sheets.append(
            (label + " · figure", *[i.crop((x - 185, 15, x + 185, 978)) for i in shots])
        )
        cx = {"front": 237, "q34": 583, "side": 900, "back": 1274}[v]
        sheets.append(
            (
                label + " · collar",
                load(before, "detail", v),
                drawcrop(shots[1], cx, 285, 190, 192),
                load(after, "detail", v),
            )
        )
        cx = {"front": 246, "q34": 590, "side": 905, "back": 1275}[v]
        sheets.append(
            (
                label + (" · yoke" if v == "back" else " · placket and pocket"),
                load(before, "detail", v + "_sewing"),
                drawcrop(shots[1], cx, 251 if v == "back" else 392, 164, 232),
                load(after, "detail", v + "_sewing"),
            )
        )
    A = guitar(audit / (before + "g") / "match", "full")
    B = guitar(audit / (after + "g") / "match", "full")
    for view, no, x in [("Front", "mt_front", 265), ("Three-quarter", "mt_m16", 850)]:
        ref, a = A[view]
        sheets.append(("Guitar " + view + " · figure", a, ref, B[view][1]))
        cx = 175 if view == "Front" else 178
        cy = 115 if view == "Front" else 118
        sheets.append(
            (
                "Guitar " + view + " · collar and closure",
                load(before + "g", "detail", no),
                drawcrop(artg, x + cx, 150 + cy, 190, 192),
                load(after + "g", "detail", no),
            )
        )
    return sheets


def deck(sheets):
    data = list(sheets)
    for i in [1, 12]:
        name, a, r, b = data[i]
        data.append(("control", a, r, a))
    rng = random.Random(90261)
    rng.shuffle(data)
    flags = [False, True] * (len(data) // 2)
    rng.shuffle(flags)
    key = {}
    for rid in [1, 2]:
        directory = Path("blind") / after / ("reader" + str(rid))
        directory.mkdir(parents=True, exist_ok=True)
        key[str(rid)] = {}
        for i, (name, a, ref, b) in enumerate(data):
            switch = flags[i] ^ (rid == 2)
            w, h = (286, 578) if "figure" in name or a.height > 940 else (398, 424)
            sheet = Image.new("RGB", (3 * w + 32, h + 45), paper)
            pen = ImageDraw.Draw(sheet)
            for j, im in enumerate([b, ref, a] if switch else [a, ref, b]):
                x = 8 + j * (w + 8)
                scaled = ImageOps.contain(im, (w, h), R)
                sheet.paste(
                    scaled, (x + (w - scaled.width) // 2, 38 + (h - scaled.height) // 2)
                )
                pen.text(
                    (x, 7), ["A", "Drawing", "B"][j], font=font(18, True), fill=ink
                )
            fn = f"{i+1:02}.png"
            sheet.save(directory / fn)
            if name == "control":
                with Image.open(directory / fn) as stored:
                    left = stored.crop((8, 38, 8 + w, 38 + h))
                    right = stored.crop(
                        (8 + 2 * (w + 8), 38, 8 + 2 * (w + 8) + w, 38 + h)
                    )
                    assert left.tobytes() == right.tobytes()
            key[str(rid)][fn] = [name, "A" if switch else "B"]
    Path("audit/blind_key.json").write_text(json.dumps(key, indent=1))


def sheet(rows):
    base = sheet_base(after, after + "g")
    # Four native collar views plus the two unobscured standing closures and
    # both playing collars at a scale where needle lines remain visible.
    detail = [r for r in rows if "collar" in r[0]] + [rows[2], rows[5]]
    card = Image.new("RGB", (2176, 2040 + 4 * 476 + 80), paper)
    card.paste(base)
    draw = ImageDraw.Draw(card)
    draw.text((32, 2050), "Collar and closure", font=font(34, True), fill=ink)
    for i, (label, _, ref, im) in enumerate(detail):
        x = 32 + 1066 * (i % 2)
        y = 2120 + 476 * (i // 2)
        draw.text((x, y), label, font=font(24, True), fill=ink)
        for j, (name, img) in enumerate(
            [("Drawing", ref), (after + "g" if "Guitar" in label else after, im)]
        ):
            off = x + j * 518
            draw.text((off, y + 34), name, font=font(19), fill=ink)
            actual = ImageOps.contain(img, (484, 387), R)
            card.paste(actual, (off, y + 62))
    card.save("am_jade_sheet.jpg", quality=95, subsampling=0, optimize=True)


if __name__ == "__main__":
    data = rows()
    deck(data)
    sheet(data)

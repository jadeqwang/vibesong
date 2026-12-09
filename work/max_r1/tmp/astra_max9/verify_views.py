"""Render matching camera batches on the shared GPU, then run both canonical head scorers."""

from pathlib import Path
import subprocess, json, shutil, os
from PIL import Image
import sys

R7 = Path("../astra_max7")
R8 = Path("../astra_max8")


def read(p):
    return json.loads(Path(p).read_text())


body = "../astra_body/audit/ab2/body_cam.json"
score = "../collab_clothes/neck_fable/audit/scored_xmn20.json"
play = "../astra_max5/audit/am60_match.json"
look = "../collab_clothes/audit/xmc_look.json"
ident = "../collab_clothes/audit/xmc_look_id.json"
glook = "../astra_guitar/ag14_look.json"


def batch(tag, light, groups):
    job = tag + "_" + "_".join(m for m, _ in groups)
    dest = Path("tmp/batches") / job
    dest.mkdir(parents=True, exist_ok=True)
    ref = Path("build") / (tag + ".glb")
    shots = []
    targets = {}
    for mode, cam in groups:
        for shot in read(cam):
            key = shot["name"]
            assert key not in targets or targets[key].parent.name == mode
            targets[key] = Path("audit") / tag / mode / (key + ".png")
            shots.append(shot)
    assert len(shots) <= 30
    if all(
        p.is_file()
        and (dest / p.name).is_file()
        and min(p.stat().st_mtime, (dest / p.name).stat().st_mtime)
        >= ref.stat().st_mtime
        for p in targets.values()
    ):
        return
    camfile = dest / "shots.json"
    camfile.write_text(json.dumps(shots))
    print(job, "start", flush=True)
    with (dest / "render.log").open("w") as log:
        subprocess.run(
            [
                os.environ["GATE"],
                "tmp/viewer/render.sh",
                str(ref),
                str(camfile),
                str(dest),
                light,
            ],
            stdout=log,
            stderr=subprocess.STDOUT,
            check=True,
        )
    for s in shots:
        key = s["name"]
        p = dest / (key + ".png")
        with Image.open(p) as im:
            assert im.size == tuple(s.get("size", s.get("res", [960, 960])))
            im.verify()
        out = targets[key]
        out.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(p, out)
    print(job, "done", flush=True)


def score_head(tag):
    subprocess.run(
        [
            os.environ["GATE"],
            "env",
            "CUDA_VISIBLE_DEVICES=",
            sys.executable,
            "../astra_max2/am_score.py",
            tag,
        ],
        check=True,
    )
    for mode in ["raw", "masked"]:
        result = subprocess.check_output(
            [
                sys.executable,
                "../collab_clothes/audit/xmc_cells.py",
                "audit/canonical/" + tag + "/" + mode + ".json",
            ],
            text=True,
        ).strip()
        print(tag, mode, result, flush=True)
        assert result == "CELLS 39/39 []"


def main():
    batch("am90", glook, [("detail", "audit/am90_detail.json")])
    batch("am90", look, [("basebody", body)])
    batch("am90g", glook, [("match", play)])
    batch("am90g", glook, [("detail", "audit/am90g_detail.json")])
    subprocess.run([sys.executable, "review.py"], check=True)
    subprocess.run([sys.executable, "measure.py"], check=True)
    Path("audit/final_blind_ready").touch()
    batch("am90", look, [("scored", score)])
    batch("am90", ident, [("scored_id", score)])
    score_head("am90")
    batch("am90g", look, [("scored", score)])
    batch("am90g", ident, [("scored_id", score)])
    batch("am90g", ident, [("matchid", play)])
    batch("am90g", glook, [("eyes", "../astra_max5/audit/am60_eyes.json")])
    score_head("am90g")
    for mode in ["detail2", "blinktest"]:
        batch("am90", look, [(mode, R8 / "audit" / (mode + ".json"))])
    batch("eyes_am70g", ident, [("matchid", play)])
    for tag in ["eyes_am70", "eyes_am70g", "am90", "am90g"]:
        probe = "am9probe_" + tag
        batch(probe, look, [("scored", score)])
        if tag.endswith("g"):
            batch(probe, glook, [("match", play)])
    subprocess.run([sys.executable, "pixels.py"], check=True)
    subprocess.run([sys.executable, "collar_pixels.py"], check=True)


if __name__ == "__main__":
    main()

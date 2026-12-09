"""Production acoustic fret-pose FK and representative root-stationary walk-strum poses."""
import json
import struct
import sys
from pathlib import Path

import numpy as np
from scipy.spatial.transform import Rotation

ROOT = Path(__file__).resolve().parents[5]
C3 = ROOT / "work/charlie_r1/tmp/opus_c3"
C7 = ROOT / "work/charlie_r1/tmp/opus_c7"
sys.path.insert(0, str(C3))
import glbpose


def header(path):
    with path.open("rb") as stream:
        stream.seek(12)
        size = struct.unpack("<II", stream.read(8))[0]
        doc = json.loads(stream.read(size))
        return doc, stream.tell() + 8


def finger_samples(path, chord):
    doc, _ = header(path)
    nodes = {node["name"]: node for node in doc["nodes"]}
    names = [node["name"] for node in doc["nodes"]]
    parent = {names[j]: n["name"] for n in doc["nodes"] for j in n.get("children", [])}
    hand = np.eye(4)
    hand[:3, 3] = chord["hand"]["p"]
    hand[:3, :3] = Rotation.from_quat(chord["hand"]["q"]).as_matrix()
    solved = {"LeftHand": hand}

    def solve(name):
        if name not in solved:
            local = glbpose._local(nodes[name])
            scale = np.linalg.norm(local[:3, :3], axis=0)
            local[:3, :3] = Rotation.from_quat(chord["bones"][name]).as_matrix() @ np.diag(scale)
            solved[name] = solve(parent[name]) @ local
        return solved[name]

    points = {}
    for pt in chord["sample_pts"]:
        coords = [w * (solve(name)[:3] @ np.r_[off, 1]) for name, off, w in
                  zip(pt["bones"], pt["off"], pt["w"], strict=True)]
        points.setdefault(pt["label"], []).append(sum(coords))
    return points


def chord_results(model):
    out = {}
    native = ROOT / "engine/assets/cast_gltf/charlie_w.glb"
    for f in sorted((ROOT / "engine/assets/fret").glob("pose_charlie_acoustic_*.json")):
        chord = json.loads(f.read_text())
        prev = finger_samples(C7 / "build/oc7_final.glb", chord)
        current = finger_samples(model, chord)
        original = finger_samples(native, chord)

        def target_errors(points):
            return {k: float(1000 * np.linalg.norm(np.mean(points["tip_" + k], axis=0) - xyz))
                    for k, xyz in chord["targets"].items()}

        out[chord["chord"]] = {
            "samples": sum(len(v) for v in current.values()),
            "max_sample_change_from_oc7_mm": float(1000 * max(np.linalg.norm(np.subtract(current[k], v), axis=1).max() for k, v in prev.items())),
            "candidate_raw_target_error_mm": target_errors(current),
            "oc7_raw_target_error_mm": target_errors(prev),
            "production_native_target_error_mm": target_errors(original),
            "source": str(f.relative_to(ROOT)),
        }
    return out


def motion_samples(clip):
    doc, offset = header(clip)
    with clip.open("rb") as stream:
        def data(i):
            acc = doc["accessors"][i]
            view = doc["bufferViews"][acc["bufferView"]]
            n = {"VEC4": 4, "SCALAR": 1}[acc["type"]]
            assert acc["componentType"] == 5126 and "byteStride" not in view
            stream.seek(offset + view.get("byteOffset", 0) + acc.get("byteOffset", 0))
            return np.fromfile(stream, dtype="<f4", count=acc["count"] * n).reshape(-1, n)

        poses = {i: {} for i in [0.125, 0.375, 0.625, 0.875]}
        times = {}
        parent = {child: i for i, node in enumerate(doc["nodes"]) for child in node.get("children", [])}
        def global_rest(i):
            m = glbpose._local(doc["nodes"][i])
            return global_rest(parent[i]) @ m if i in parent else m

        anim = doc["animations"][0]
        for channel in anim["channels"]:
            node_i = channel["target"]["node"]
            if channel["target"]["path"] != "rotation":
                continue
            node = doc["nodes"][node_i]
            local = Rotation.from_quat(node.get("rotation", [0, 0, 0, 1]))
            basis = global_rest(node_i)[:3, :3]
            basis = Rotation.from_matrix(basis / np.linalg.norm(basis, axis=0))
            sampler = anim["samplers"][channel["sampler"]]
            ts, qs = data(sampler["input"]).ravel(), data(sampler["output"])
            for fract, pose in poses.items():
                j = round((len(ts) - 1) * fract)
                assert fract not in times or times[fract] == float(ts[j])
                times[fract] = float(ts[j])
                # Player clip is on an earlier model with a different bind orientation.
                # Transfer the world-space delta from its rest, in Godot YXZ convention.
                rot = basis * local.inv() * Rotation.from_quat(qs[j]) * basis.inv()
                y, x, z = rot.as_euler("YXZ", degrees=True)
                pose[node["name"]] = [float(x), float(y), float(z)]
        return [(f"strum_{int(fract * 1000)}", times[fract], pose) for fract, pose in poses.items()]


if __name__ == "__main__":
    model, out_dir = map(Path, sys.argv[1:3])
    rom = json.loads((C3 / "build/oc01_romshots.json").read_text())
    proxy = next(sh for sh in rom if sh["name"] == "guitar_approx_proxy")
    look = next(sh for sh in rom if sh["name"] == "guitar_approx")
    clip = ROOT / "engine/assets/cast_gltf/charlie_walkstrum_song.glb"
    poses = motion_samples(clip)
    extra = []
    for name, ts, pose in poses:
        extra += [dict(look, name=name, pose=pose), dict(proxy, name=name + "_proxy", pose=pose)]
    out_dir.joinpath("production_shots.json").write_text(json.dumps(extra, indent=1))
    out_dir.joinpath("rom_shots.json").write_text(json.dumps(rom + extra, indent=1))
    report = {"chords": chord_results(model), "motion_clip": str(clip.relative_to(ROOT)),
              "frames_seconds": {name: ts for name, ts, _ in poses}}
    out_dir.joinpath("production.json").write_text(json.dumps(report, indent=2))

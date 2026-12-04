#!/usr/bin/env python3
"""World-completion events for the drawn-look ROOM TEST, Room A 86.4-94.2 (Fable, docs/art_direction_half2_world.md 9.6 cue table).

Two channels: f (fixture, graphite structure) and g (function, colour). Field events ("events") are fronts that leave an origin
and cross the ground; object events ("objects") act on named native objects (draw, ship, solve pop-up, hold flat).
Positions: either "pos" in metres (Godot world) or "pos_of": [native ids] (centre of their bounding box, resolved in Godot).
Output: look/drawn/events_rooma.json, read by look/drawn/drawn_look.gd (--look drawn --drawn_events res://look/drawn/events_rooma.json).

Cues (song seconds; beat 0.411 s):
  86.40           state: SKETCH (f 0.5) within 20 m of the trio, BLANK beyond; gate and receiver lie flat
  86.63/.87/87.10 draw x3: Jade's three slashes are the slab's three strokes, slab f 0 -> 1 (rainbow tint on each)
  87.26-87.81     nothing (no action, no change)
  88.86           ship: Charlie lands on the plate -> plate LIVE (f 1, g 1) + an amber splash (g) round it
  89.68           solve (small): the receiver post pops up (spring)
  89.95           chord: Max, a cyan ring from the amp, 14 m in two beats: SKETCH -> FIXTURE; receiver / strut / cables /
                  slab go to FUNCTION (g 0.5) as the ring reaches them (FUNCTIONS lights)
  92.56/.90/93.20 chord x3 (hey hey hey): three small cyan rings from the amp
  92.56-94.20     colour: Jade colours the slab bridge as she crosses, g 0.5 following her feet (rainbow)
  94.20           solve: the gate pops up (the climb terraces are past this test)
"""
import colorsys, json, sys
from pathlib import Path

U = 44.375
ROOT = Path(__file__).resolve().parents[2]
CYAN = [0.15, 0.75, 1.0]; AMBER = [1.0, 0.62, 0.15]


def rainbow(i, n=7):
    return [round(x, 3) for x in colorsys.hsv_to_rgb((i % n) / n, 0.85, 1.0)]


def main(out=ROOT / "look/drawn/events_rooma.json", v2=False):
    """v2 (r12, Jade 2026-12-03 "puzzles raise, music cleans, dance colours"): the receiver solve sends a RAISE wave that pops the
    flat (BLANK) pieces round the room upright one after another; the bridge colour comes from the trio's ON-BEAT footfalls (runtime
    footprints, "steps") instead of Jade's hip path; everything else as v1."""
    ev, obj = [], []
    # 86.40 state: SKETCH round the trio (t0 far back = already true when the room appears)
    ev.append({"t0": -100.0, "pos": [17.3, 0.6, 1.5], "radius": 20.0, "speed": 1e4, "target": 0.5, "chan": "f", "tag": "state:sketch"})
    # draw x3: the slab (carved FIXTURES / FUNCTIONS faces + the stele it stands in)
    slab = ["rooma_carve_fixtures", "rooma_carve_functions", "rooma_carve_functions_floor"]
    obj.append({"ids": slab, "tag": "slab", "steps": [{"t": 86.63, "f": 0.34}, {"t": 86.87, "f": 0.67}, {"t": 87.10, "f": 1.0},
                                                      {"after": "chord", "g": 0.5}], "hold_f": True})
    for i, t in enumerate([86.63, 86.87, 87.10]):
        ev.append({"t0": t, "pos_of": slab, "radius": 2.2, "speed": 14.0, "target": 0.0, "chan": "g", "tint": rainbow(i * 2), "tag": "draw:tint"})
    # ship: the plate
    plate = ["rooma_plate_base", "rooma_plate_slab", "rooma_plate_edge0", "rooma_plate_edge1", "rooma_plate_edge2", "rooma_plate_edge3"]
    obj.append({"ids": plate, "tag": "plate", "steps": [{"t": 88.86, "f": 1.0, "g": 1.0}]})
    ev.append({"t0": 88.86, "pos_of": plate, "radius": 1.6, "speed": 4.0, "target": 0.6, "chan": "g", "tint": AMBER, "tag": "ship"})
    # solve (small): the receiver pops up; then FUNCTION when the chord ring reaches it
    recv = ["rooma_recv_base", "rooma_recv_post", "rooma_recv_ring", "rooma_recv_gem", "rooma_recv_fin", "rooma_socket_ring", "rooma_socket_box", "rooma_socket_hole"]
    obj.append({"ids": recv, "tag": "receiver", "pop": 89.68, "hold_f": True, "steps": [{"after": "chord", "f": 1.0, "g": 0.5}]})
    # chord: the cyan ring from the amp
    amp = ["rooma_amp_cab"]
    ev.append({"t0": 89.95, "pos_of": amp, "radius": 14.0, "speed": 17.0, "target": 1.0, "chan": "f", "tint": CYAN, "tag": "chord"})
    working = ["rooma_strut_bar", "rooma_strut_cup", "rooma_strut_gem", "rooma_strut_fin", "rooma_amp_cab", "rooma_amp_grille", "rooma_amp_stripe",
               "rooma_amp_lens", "rooma_amp_knob"] + ["rooma_cable%d" % i for i in range(14)]
    obj.append({"ids": working, "tag": "beam path", "steps": [{"after": "chord", "g": 0.5}]})
    for t in [92.56, 92.90, 93.20]:
        ev.append({"t0": t, "pos_of": amp, "radius": 5.0, "speed": 12.0, "target": 1.0, "chan": "f", "tint": CYAN, "tag": "chord:hey"})
    if v2:
        # puzzles RAISE: the receiver's solve pops the BLANK pieces in a ring round the room, one after another (spring)
        ev.append({"t0": 89.68, "pos_of": recv, "radius": 170.0, "speed": 45.0, "target": 0.5, "chan": "f", "spring": True, "tint": rainbow(1),
                   "tag": "solve:raise"})
    # colour: Jade's feet across the slab bridge 92.56-94.2
    J = json.load(open(ROOT / "data/drop_live_jade.json")); hz = J["hz"]; t0 = J["from"]
    k = 0; t = 92.56
    while not v2 and t <= 94.2 and round((t - t0) * hz) < len(J["hips"]):
        h = J["hips"][round((t - t0) * hz)]
        ev.append({"t0": round(t, 3), "pos": [h[0] / U, h[1] / U - 0.8, h[2] / U], "radius": 1.4, "speed": 4.0, "target": 0.5, "chan": "g",
                   "tint": rainbow(k), "tag": "colour:jade"})
        k += 1; t += 0.137   # one per 16th note at the act-3 tempo
    # gate lies flat until the solve at 94.2
    gate = ["rooma_gate_postL", "rooma_gate_postR", "rooma_gate_lintel", "rooma_gate_lamp0", "rooma_gate_lamp1", "rooma_gate_lamp2", "rooma_gate_field"]
    obj.append({"ids": gate, "tag": "gate", "pop": 94.20, "hold_f": True})
    ev.sort(key=lambda e: e["t0"])
    J = {"about": "Room A 86.4-94.2 world-completion cues (Fable world doc 9.6)" + (" v2 r12: raise / clean / colour" if v2 else ""),
         "base_f": 0.0, "base_g": 0.0,
         "sky": {"t": [86.4, 86.5], "complete": [1.0, 1.0]},
         "replace": ["avenue_%d" % i for i in range(9)], "events": ev, "objects": obj}
    if v2:
        TJ = json.load(open(ROOT.parents[1] / "analysis/timing.json"))["beat_grid"]["beats"]
        beats = [round(b["t"] if isinstance(b, dict) else b, 4) for b in TJ]
        J["steps"] = {"from": 92.45, "to": 94.25, "beats": [b for b in beats if 92.0 <= b <= 94.6], "tol": 0.11, "radius": 1.3, "beat_s": 0.411,
                      "target": 0.55, "tints": {"max": CYAN, "charlie": AMBER, "jade": "rainbow"}}
        J["raise"] = {"centre": [17.3, 0.6, 1.5], "r0": 19.0, "r1": 160.0, "min_h": 0.8, "max_w": 80.0}
    json.dump(J, open(out, "w"), indent=1)
    print(out, len(ev), "field events,", len(obj), "object groups")


if __name__ == "__main__":
    if "--v2" in sys.argv: main(ROOT / "look/drawn/events_rooma_v2.json", v2=True)
    else: main()

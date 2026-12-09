# Charlie c9 acoustic fret poses

The two pose files use the production fret-hold schema. A5 is Charlie’s active chord in the v7 cast. C is the alternate chord. To select either pose in a build using this hand, set the Charlie entry in that build’s fret cast to the matching sidecar filename. The engine reads it through `loadFret`, `setupFret`, and `poseFret`. The files here are private candidates.

The solver used the visible `JadeSkinPaint_XccArm` surface on `CharlieBody`, deduplicated to 1,545 left-hand vertices, with the existing acoustic geometry, chord definitions, and recorded guitar-relative shoulder positions. The two poses carry their own skin sample offsets and weights for this hand. Each uses a fixed local finger rotation per joint and runtime two-bone arm IK.

| Chord | Original pose on c9 | Native release hand | C9 sidecar | Maximum neck intersection on fitted hand | Minimum palm clearance |
|---|---:|---:|---:|---:|---:|
| A5 | 219.92 mm | 8.38 mm | 3.41 mm | 0.99 mm | 3.74 mm |
| C | 233.94 mm | 7.32 mm | 1.55 mm | 0.20 mm | 3.84 mm |

The three pose columns report worst pressing-pad error at p95 across 82 shoulder positions sampled from the source pose dump. The engine fret code performed wrist IK, set the hand and finger rotations, and collected the 210 skin QA sample positions per chord. An error of 4 mm or less passes the project’s contact threshold. The clearance columns measure all 1,545 fitted vertices against the acoustic neck model at the solved pose. The proof covers fretting-hand contact at the recorded shoulder positions. Full-scene guitar placement, strap behavior, and right-hand strumming remain untested.

The hand mesh, skin weights, bind matrices and local transforms have the same digest on oc7 and c9. The final ac9x8 proof is in `runtime_ac9x8.json` and `hand_parity_ac9x8.json`. File hashes for the tested GLB, views, sidecars and results are in `ac9x8.sha256`.

To regenerate from this directory using the Charlie environment, run the following commands on CPU.

```bash
export TMPDIR="$PWD/tmp" PYTHONDONTWRITEBYTECODE=1
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
../../../../.venv/bin/python solve.py ../../build/ac9_final.glb A5
../../../../.venv/bin/python solve.py ../../build/ac9_final.glb C
node verify.mjs ../../build/ac9_final.glb runtime_result.json
../../../../.venv/bin/python hand_geometry.py ../../../opus_c7/build/oc7_final.glb ../../build/ac9_final.glb > hand_parity.json
```

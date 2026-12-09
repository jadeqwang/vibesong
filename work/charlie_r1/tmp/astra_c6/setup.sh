#!/bin/bash
set -eu
cd "$(dirname "$0")"
H=../opus_c5/head
mkdir -p build scripts metric/out tmp/data view
cp -Rn "$H/godot" .
grep -q 'window/size/no_focus=true' godot/project.godot
for f in male gpu.sh ac_pix.py ac_measure.py ac_cells.py seg_body_turn.npz xcc_cam2.json ac_look.json; do ln -sfn "$(realpath "$H/$f")" "$f"; done
cp "$H"/{ac_run15.py,ac_masked.py,score_locked.sh} .
ln -sfn "$(realpath "$H/metric/ref")" metric/ref
for n in oc5u oc5u_id oc5u_m; do ln -sfn "$(realpath "$H/metric/out/$n")" "metric/out/$n"; done
for n in r_oc5u r_oc5uid; do ln -sfn "$(realpath "../opus_c5/$n")" "$n"; done
ln -sfn "$(realpath "$H/build/oc5u.glb")" build/oc5u.glb
ln -sfn "$(realpath ../opus_c5/body/build/oc5u_views.json)" build/oc5u_views.json
sed 's/ ac4z / oc5u /g;s/ ac4z >/ oc5u >/g' "$H/gates.sh" > gates.sh
chmod +x gates.sh
sed 's@build/turn_shots.json@build/oc5u_views.json@' "$H/rend_turn.sh" > turn.sh
chmod +x turn.sh
cat > env.sh <<'ENV'
export TMPDIR="$PWD/tmp" PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=2 OMP_NUM_THREADS=2 MKL_NUM_THREADS=2 XDG_DATA_HOME="$PWD/tmp/data" XDG_CACHE_HOME="$PWD/tmp/cache" MPLCONFIGDIR="$PWD/tmp/mpl"
P=/home/jade/Documents/vibesong/work/charlie_r1/.venv/bin/python
ENV
ln -sfn "$(realpath ../astra_c4/ac_raster.so)" ac_raster.so
ln -sfn "$(realpath ../astra_c4/build/ac4y_romshots.json)" build/ac4y_romshots.json
cp -Rn ../opus_c5/body/ac_jolt .
grep -q 'window/size/no_focus=true' ac_jolt/project.godot

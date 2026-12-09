#!/usr/bin/env bash
# From anywhere: proof/run.sh /absolute/candidate.glb /absolute/candidate_views.json [tag]
set -euo pipefail
glb=$(realpath "$1")
views=$(realpath "$2")
tag=${3:-$(basename "$glb" .glb)}
[[ "$tag" =~ ^ac9[a-zA-Z0-9_]+$ ]]
cd "$(dirname "$0")"
out="runs/$tag"
mkdir -p "$out" tmp/data tmp/config tmp/cache
export TMPDIR="$PWD/tmp" XDG_DATA_HOME="$PWD/tmp/data" XDG_CONFIG_HOME="$PWD/tmp/config" XDG_CACHE_HOME="$PWD/tmp/cache"
export PYTHONDONTWRITEBYTECODE=1 MPLCONFIGDIR="$PWD/tmp/config/mpl" CUDA_CACHE_PATH="$PWD/tmp/cache/cuda"
export TORCH_HOME="$PWD/tmp/cache/torch" TORCH_EXTENSIONS_DIR="$PWD/tmp/cache/torch_extensions"
mkdir -p "$TORCH_HOME/hub/checkpoints"
for weights in alexnet-owt-7be5be79.pth vgg16-397923af.pth; do
  ln -sfn "$HOME/.cache/torch/hub/checkpoints/$weights" "$TORCH_HOME/hub/checkpoints/$weights"
done
export OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 MKL_NUM_THREADS=2 NUMEXPR_NUM_THREADS=2 OPENCV_FOR_THREADS_NUM=2
export MALLOC_ARENA_MAX=2
python_bin=../../../.venv/bin/python
yield=../../../../../tools/collab/gpu_yield.sh
gpu=(taskset -c "$(python3 -c 'import os; print(",".join(map(str, sorted(os.sched_getaffinity(0))[:2])))')" "$yield")
engine="$HOME/opt/godot-4.7.2/Godot_v4.7.2-stable_linux.x86_64"
c3=../../opus_c3/build
grep -qx 'window/size/no_focus=true' godot/project.godot
grep -qx 'window/size/no_focus=true' ac_jolt/project.godot
sha256sum "$glb" "$views" > "$out/current.sha256"
if [[ -e "$out/inputs.sha256" ]]; then cmp "$out/inputs.sha256" "$out/current.sha256"; else cp "$out/current.sha256" "$out/inputs.sha256"; fi
for name in shots.json expr_shots.json base.npz; do
  ln -sfn "$(realpath "$c3/oc02_$name")" "build/${tag}_$name"
done
step() {
  local name=$1
  shift
  if [[ -f "$out/$name.ok" ]]; then return; fi
  echo "[$(date -Is)] $name" | tee -a "$out/progress.log"
  "$@" > "$out/$name.log" 2>&1
  touch "$out/$name.ok"
}
step production "$python_bin" production.py "$glb" "$out"
step engine_fret node engine_fret.mjs "$glb" "$out/engine_fret.json"
step boot_data "$python_bin" boot_pairs.py "$glb" "$views" "$out"
step boot_jolt "${gpu[@]}" ./gpu.sh "$engine" --headless --rendering-driver dummy --path ac_jolt -s foot_pairs.gd -- "$PWD/$out/boot_pairs"
for mode in film id; do
  dest="metric/out/$tag"
  look=ac_look.json
  if [[ $mode == id ]]; then dest+="_id"; look="$c3/oc02_id.json"; fi
  mkdir -p "$dest"
  for spec in render render_expr; do
    step "${mode}_$spec" "${gpu[@]}" godot/render.sh "$glb" "$c3/oc02_$spec.json" "$dest" "$look"
  done
done
step head "$python_bin" compare.py "$tag" head
step rom_render "${gpu[@]}" godot/render.sh "$glb" "$out/rom_shots.json" "$out/rom" ac_look.json
step rom "$python_bin" compare.py "$tag" rom
for spec in neutral expr masked; do
  opts=(ac_run15.py "$tag")
  case "$spec" in
    expr) opts+=("build/${tag}_expr_shots.json");;
    masked) opts=(ac_masked.py "$tag");;
  esac
  step "score_$spec" "${gpu[@]}" ./gpu.sh "$python_bin" "${opts[@]}"
done
step cells "$python_bin" ac_cells.py "$tag"
step cells_m "$python_bin" ac_cells.py "${tag}_m"
cmp "$out/inputs.sha256" <(sha256sum "$glb" "$views")
"$python_bin" compare.py "$tag" summary

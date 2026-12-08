# Source from the astra_max2 work folder.
export AG_ROOT="$PWD" TMPDIR="$PWD/audit/scratch" PYTHONDONTWRITEBYTECODE=1
export PY="$PWD/../../.venv/bin/python" XMG_BUILD="${XMG_BUILD:-$PWD/../collab_clothes/guitar_fable/build/xmc90L6.glb}"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 XMG_TEX=512 XMG_METAL_TRIS=6000
export PYTHONPATH="$PWD/../astra_guitar:$PWD/../astra_body"
export GATE="$(realpath ../../../../tools/collab/gpu_yield.sh)" VIEW="$(realpath ../astra_hair/godot/render.sh)"
export LOOK="$(realpath ../astra_guitar/ag14_look.json)"

mkdir -p "$TMPDIR"

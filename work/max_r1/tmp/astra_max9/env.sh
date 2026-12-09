ROOT=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
cd "$ROOT"
export TMPDIR="$ROOT/tmp" PYTHONDONTWRITEBYTECODE=1 AG_ROOT="$ROOT"
export PY="$ROOT/../../.venv/bin/python"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
export PYTHONPATH="$ROOT:$ROOT/../astra_max7:$ROOT/../astra_max7/tmp/lib:$ROOT/../fable_max6:$ROOT/../astra_max5:$ROOT/../opus_max4:$ROOT/../astra_max3:$ROOT/../astra_max2:$ROOT/../astra_guitar:$ROOT/../astra_body"
export GATE="$(realpath ../../../../tools/collab/gpu_yield.sh)" LOOK="$(realpath ../astra_guitar/ag14_look.json)"
mkdir -p "$TMPDIR" audit build blind

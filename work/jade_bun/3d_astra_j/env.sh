# Environment for the bun j release and its shared relay utilities.
export TMPDIR="$PWD/tmp" PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=2 MKL_NUM_THREADS=2
PY=../../jade_r15/.venv/bin/python
export PYTHONPATH="$PWD/../3d_opus_i${PYTHONPATH:+:$PYTHONPATH}"

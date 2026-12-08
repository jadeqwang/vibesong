#!/bin/bash
# Reproducible opus_c3 builds from Astra's ac18. usage: oc_build.sh SOLE_TAG(k1|k3)
set -eu
cd "$(dirname "$0")"; export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=2 TMPDIR=$PWD/tmp
P=../../.venv/bin/python
cp build/ac18.glb tmp/_b1.glb                                     # lumbar tag DROPPED (blind ties R1 2/4, R2 1-1-2)
$P scripts/oc_shoulder.py tmp/_b1.glb    tmp/_b2.glb 0.022 .15 .04 .005 120    # tag shoulder (s4)
if [ "${1:-k3}" = k1 ]; then $P scripts/oc_sole.py tmp/_b2.glb build/oc01.glb 1.43 1.31 1.23
else $P scripts/oc_sole.py tmp/_b2.glb build/oc01.glb 1.43 1.31 1.23 1.08; fi  # tag sole
$P scripts/oc_cap2.py     build/oc01.glb build/oc02.glb 0.02 -0.03 -0.14        # HEAD tag cap droop + hair tuck (d1, blind R2 win)
cp build/ac18_bare.glb build/oc01_bare.glb; cp build/ac18_bare.glb build/oc02_bare.glb   # body untouched -> bare identical
rm -f tmp/_b1.glb tmp/_b2.glb
sha256sum build/oc01.glb build/oc02.glb build/oc01_bare.glb build/ac18_bare.glb

#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
base="${1:?pass the source build tag}"
tag="${2:?pass a fresh aw1 candidate tag}"
[[ "$tag" =~ ^aw1[a-zA-Z0-9]+$ && ! -e "build/$tag.glb" ]]
export TMPDIR="$PWD/tmp" OPENBLAS_NUM_THREADS=1
prj="tmp/astra_w1/${tag}_godot"
mkdir "$prj"
cp -a godot/. "$prj/"
(cd "$prj" && patch -p2 < "$OLDPWD/aw1/aw1_eye.patch")
.venv/bin/python tools/aw1_blink_refs.py "$base" "$prj/render.sh"
AW1_GLINT=1 AW1_SKIRT=1 AW1_GUARD=1 AW1_BACKING=1 AW1_ANIM=1 .venv/bin/python tools/aw1_build.py "$tag" "$base"
mkdir -p "metric/out/$tag"
.venv/bin/python tools/aw1_manifest.py "$base" "$tag"

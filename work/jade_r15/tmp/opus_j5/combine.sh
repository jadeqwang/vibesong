#!/bin/bash
# Stack the kept oj* tags onto a source GLB. usage: combine.sh IN.glb OUT.glb "tag tag ..."
# tags: hand cuff patch shoes pockets hair   (each is a pure delta script; order-independent except shared meshes)
set -eu
cd "$(dirname "$0")"
P=../../.venv/bin/python
in=$1; out=$2; tags=$3
cur=$(mktemp -p tmp combXXXX.glb); cp "$in" "$cur"
for t in $tags; do
  nxt=$(mktemp -p tmp combXXXX.glb)
  case $t in
    hand)    $P oj_hand.py "$cur" "$nxt" ${HAND_ARGS:-spread_keep=0.15 curl1=0 curl2=0 thumb=0} >/dev/null ;;
    cuff)    $P oj_cuff.py "$cur" "$nxt" >/dev/null ;;
    patch)   $P oj_patch.py "$cur" "${PATCH_TEX:-tex_oj/jacket_patch_r2.png}" "$nxt" ;;
    shoes)   $P shoes/make_oj_sh.py "$cur" "$nxt" >/dev/null ;;
    pockets) $P pockets/make_oj_pk.py "$cur" "$nxt" >/dev/null ;;
    hair)    $P hairfix/fix_hair.py "$cur" "$nxt" >/dev/null ;;
    *) echo "unknown tag $t"; exit 1 ;;
  esac
  rm -f "$cur"; cur=$nxt
done
mv "$cur" "$out"; echo "built $out from $in with: $tags"

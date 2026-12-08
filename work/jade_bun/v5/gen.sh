#!/bin/bash
# gen.sh VIEW TAKE [EXTRA_REF:DESCRIPTION ...]  -> raw/head_VIEW_TAKE.png via gpt-image (Codex CLI image_gen) in tmux session bun5_VIEW_TAKE
# Refs: 1 padded v4 pick (in/base_VIEW.png), 2 RW origin crop, 3 paper turnaround crop, then up to 2 extra refs (master views).
set -e
V=$1; T=$2; shift 2
D=/home/jade/Documents/vibesong/work/jade_bun/v5
OUT=$D/raw/head_${V}_${T}.png
REFS=("$D/in/base_$V.png" "$D/in/rw_$V.png" "$D/in/pt_$V.png")
DESC="The SECOND reference: the origin hairstyle drawing (rewind-take-two bun sheet) in this view angle. The THIRD reference: the paper turnaround drawing of the same hairstyle in this view angle."
ORD=(FOURTH FIFTH); k=0
for x in "$@"; do p=${x%%:*}; d=${x#*:}; REFS+=("$p"); DESC="$DESC The ${ORD[$k]} reference: $d"; k=$((k+1)); done
[ ${#REFS[@]} -le 5 ] || { echo "too many refs"; exit 1; }
PROMPT="$(cat $D/prompts/_base.txt)
$DESC
$(cat $D/prompts/$V.txt)
$(cat $D/prompts/_frame.txt)"
printf '%s' "$PROMPT" > $D/raw/head_${V}_${T}.prompt.txt
printf '%s\n' "${REFS[@]}" > $D/raw/head_${V}_${T}.refs.txt
JOB=$D/raw/head_${V}_${T}.job.md
cat > $JOB <<J
Image generation job. Use your built-in image generation tool (image_gen) exactly ONCE, as an EDIT with referenced_image_paths set to these ${#REFS[@]} local files, in this order:
$(printf -- '- %s\n' "${REFS[@]}")
and with the prompt given below between the markers, verbatim (do not shorten or rewrite it). Do not view, edit or create any other files, no git, no network besides the image tool.
Then save the generated image, unmodified, as PNG at exactly: $OUT
(if the tool result is not a local file, find the newest file under ~/.codex/generated_images/ and copy it there; convert to PNG with python PIL if needed).
Finally append one line "DONE head_${V}_${T}" (or "FAILED head_${V}_${T} <reason>") to $D/codex.log.
=== PROMPT START ===
$PROMPT
=== PROMPT END ===
J
S=bun5_${V}_${T}
tmux kill-session -t $S 2>/dev/null || true
tmux new-session -d -s $S "cd /home/jade/Documents/vibesong && codex exec -c model_reasoning_effort=low -s workspace-write --skip-git-repo-check - < $JOB > $D/raw/head_${V}_${T}.codex.txt 2>&1; echo EXIT \$? >> $D/raw/head_${V}_${T}.codex.txt"
echo started $S

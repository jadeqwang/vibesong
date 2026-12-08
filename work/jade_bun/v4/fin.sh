#!/bin/bash
# fin.sh NAME TAKE : finishing pass on fix/head_NAME_pre.png (padded to 1024x1536) -> raw/head_NAME_fTAKE.png  (NAME = VIEW_take, e.g. back_a)
set -e
N=$1; T=$2; D=/home/jade/Documents/vibesong/work/jade_bun/v4
/home/jade/Documents/vibesong/.venv/bin/python - <<PY
from PIL import Image; import numpy as np
for s, o in (("$D/fix/head_${N}_pre.png", "$D/fix/pad_${N}_pre.png"), ("$D/al/head_${N}.png", "$D/fix/pad_${N}_orig.png")):
    b = Image.open(s).convert("RGB"); bg = tuple(int(x) for x in np.median(np.asarray(b)[:40].reshape(-1, 3), 0))
    p = Image.new("RGB", (1024, 1536), bg); p.paste(b, (0, 128)); p.save(o)
PY
OUT=$D/raw/head_${N}_f${T}.png; REFS=("$D/fix/pad_${N}_pre.png")
PROMPT="$(cat $D/prompts/_finish.txt)"
printf '%s' "$PROMPT" > ${OUT%.png}.prompt.txt; printf '%s\n' "${REFS[@]}" > ${OUT%.png}.refs.txt
JOB=${OUT%.png}.job.md
cat > $JOB <<J
Image generation job. Use your built-in image generation tool (image_gen) exactly ONCE, as an EDIT with referenced_image_paths set to these ${#REFS[@]} local files, in this order:
$(printf -- '- %s\n' "${REFS[@]}")
and with the prompt given below between the markers, verbatim. Do not view, edit or create any other files, no git, no network besides the image tool.
Then save the generated image, unmodified, as PNG at exactly: $OUT
(if the tool result is not a local file, find the newest file under ~/.codex/generated_images/ and copy it there; convert to PNG with python PIL if needed).
Finally append one line "DONE head_${N}_f${T}" (or "FAILED head_${N}_f${T} <reason>") to $D/codex.log.
=== PROMPT START ===
$PROMPT
=== PROMPT END ===
J
S=bun4f_${N}_${T}; tmux kill-session -t $S 2>/dev/null || true
tmux new-session -d -s $S "cd /home/jade/Documents/vibesong && codex exec -c model_reasoning_effort=low -s workspace-write --skip-git-repo-check - < $JOB > ${OUT%.png}.codex.txt 2>&1; echo EXIT \$? >> ${OUT%.png}.codex.txt"
echo started $S

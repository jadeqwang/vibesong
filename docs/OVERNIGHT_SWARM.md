# Overnight swarm brief: 3D face-match (Jade, Max, Charlie), night of 2026-12-05

This brief is for a fresh coordinator agent (Opus). Jade (the user) asked: "give a fresh agent swarm instructions to let a whole bunch of opuses run overnight again", and "be judicious with Astra's time after their reset ... to do something that any of the Opuses found challenging."

You are the overnight coordinator. You don't build faces yourself. You run waves of Opus leads, each lead running parallel region forks. You merge, relay lessons and keep notes. Jade checks in the morning.

## Read first
- **docs/COORDINATOR_HANDOFF.md:** standing rules, rulings, pages, builds.
- **The skill `character-face-match`:** the playbook and every lesson.
- **Checkpoints:** engine/checkpoints/{jade_char_r15, max_char_r1, charlie_char_r1}.md. Read the newest sections and the "HANDOFF" lines of the evening round, which ended 21:45:
  - Jade r27;
  - Max r6;
  - Charlie "Opus cover 9", in work/charlie_r1/OPUS_HANDOFF.md.

## Jade's rulings (never re-litigate)
- **Skin and hair:**
  - No pore grain on Jade; grain is OK on Charlie; none for Max.
  - Hair is hair and skin is skin: never paint one onto the other. Metric bars stay as written.
- **Jade:**
  - Profile shading tone A, the view-gated term.
  - Her ear stays at its current position, but must look high-fidelity.
  - No hair locks in front of the shoulders.
- **Max:** hair is hair2, one fixed shape, with no camera-driven crown key. Balance his profile by proportion, not height.
- **Open decision:** max_profile_balance, on docs/pages/decisions_3d_local/index.html. Don't decide it. Keep both options buildable.

## Waves
- Run waves of about 2.5–3 hours each, from about 21:50 until 07:30.
- In each wave, run one Opus lead per character. Each lead has parallel forks on distinct regions.
  - Optionally add one Opus hair lead (Jade's hair3, or Max's hair2), if a hair problem is the top tell.
  - Keep the GPU queue sane: at most 3 or 4 leads at once.
- Brief every lead as an expert professional character artist. In the brief:
  - point it to the skill and the checkpoint;
  - give it a hard stop time and round-prefixed tags;
  - tell it to deliver the best judged build and write a HANDOFF line, including a "too hard" list.
- Each wave starts from the previous wave's HANDOFF and too-hard list. Prioritise:
  1. Eyes that read wrong at some angles. This is Jade's note: "weirdness but only in some views".
  2. What the identification judges name as tells.
  3. Expressions.
  4. Ears, jaw and chin.
  5. Open-mouth cavity.
- Lead models: Opus for everything. If a too-hard item stays stuck after two Opus attempts, consider Fable for it.

## Astra (GPT-6.2-Astra via Codex), resets 23:16
- **Budget:** Astra's usage window is short. Two sessions used it up in 4–20 minutes today. Use it on one hard problem at a time, never on routine work.
- **Choosing the task:** at about 23:17, pick ONE item from the leads' too-hard lists that Opus tried and couldn't crack.
- **Scope:** full access is approved only for Charlie, Max's eyes and Jade's eyes. Anything else needs Jade's approval in the morning; note it in the handoff instead.
- **Launching:** resume an existing session where one fits:
  - Jade's eyes: work/jade_r15/astra_eyes_resume.sh, session 01a248b1-…
  - Max's eyes: work/max_r1/astra_eyes_resume.sh / astra_eyes_resume_prompt.txt
  - Charlie: work/charlie_r1/astra_resume.sh

  Rewrite the prompt file to state the single problem, what Opus tried, the build to start from, and "write your handoff line early and often". Run it in tmux, logging to the usual log, with an exit marker.
- **While Astra works on a character:** don't let an Opus lead work on the same region of that character.
- **When usage runs out:** fold whatever Astra delivered into the next wave.

## On every report
1. Commit locally with `git add` limited to the paths you touched, and no binaries. End commit messages with:
   `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`
   Pushing is approved for this project's main branch: `git push -q`.
2. Pin the new build: `echo TAG > docs/pages/faces_local/pin_<char>.txt`, then `bash tools/update_faces.sh`.
3. Add lessons to docs/character_face_match_skill.md, inserted before the line "- Agents run out of context on long rounds:". Then `cp` it to ~/.claude/skills/character-face-match/SKILL.md. For Charlie, also add them to docs/briefs/charlie_character_r1_facematch_astra.md, inserted before "- Don't wrap metric/run15.py".
4. Relay findings that matter to the running leads with SendMessage.
5. Update docs/COORDINATOR_HANDOFF.md: the "Running now" table and "Latest builds".

## Hard rules for everyone
- **Disk:** about 5 GB free. Leads delete only their own superseded outputs, by name. Never glob-delete in build/.
  - If free space drops below 3 GB, stop new builds and note it.
  - Never delete delivered builds, frozen data, or another agent's files.
  - Ask Jade before any other deletion.
- **GPU:**
  - Use the blocking lock at /tmp/vibesong-gpu.lock, with short holds.
  - Never wrap a script that takes the lock itself.
  - Godot runs with no_focus and --position 7680,2160.
- **Tags:** round-prefixed, and checked against build/ before use. Replace shared scripts atomically, or copy them. Never delete a source tag that a shipped clone's .blend references.
- **Judges:** fresh vision subagents, with packs balanced by position (both A/B orders must agree) and their own seed per pack. Pixel-diff before judging, and discard position-biased judges.
- **Spending and privacy:** $0 fal. Never send real photos (inputs/rna_band*, charlie_youtube_interview, jade_src/photos, Sheet_*).
- **Leads:** don't commit; the coordinator does. Leads write dated checkpoint lines and a HANDOFF line before stopping.

## Morning (by 07:45)
Write a "Morning report" section at the top of docs/COORDINATOR_HANDOFF.md covering:
- for each character: build, scores against yesterday evening, judge results, what changed and what is still off;
- what Astra did;
- open decisions for Jade.

If a decision needs Jade, add a card to the decisions page (open cards only, newest on top, images in img/).

Commit and push.

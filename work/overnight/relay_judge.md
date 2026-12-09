# Overnight relay judge (coordinator brief, Jade 2026-12-08: "as each round finishes, have either yourself or a fresh agent do a judgement call on who (astra/fable/opus) should do another round after that and what needs work")

You are a fresh judge for ONE character track that just finished a round. Inputs given in your task: track name, the finished round's report path, its sheet path, its brief path, its tmux launcher.

1. Read the finished report and LOOK at its sheet (downscale with ffmpeg to <=1800 px wide first; PIL is not installed in system python). Compare against the approved turnaround drawing yourself; do not just trust the report. Note: improvements, regressions, remaining gaps ranked by how visible they are to Jade.
2. Read docs/collab_coordinator_state.md (tail) and the Jade notes in the brief. Canon: /home/jade/.claude/projects/-home-jade-Documents-vibesong/memory/ (character rules, hair-is-hair, lineups-newest-only, heterogeneous-team).
3. Decide: is another round worth it tonight? If yes, who:
   - Astra (codex gpt-6.2-astra): steady measure-and-fit, many small geometry/texture tags, long careful runs. Free.
   - Opus (claude -p --model opus): fresh eyes after Astra, diagnosis of odd artefacts, tooling.
   - Fable (claude -p --model claude-fable-5-2): creative/judgement calls (what the drawing intends, style, painterly look decisions), not long grinding.
   Alternate models when the last one stalled; keep the same one only if it is clearly still converging.
   If the remaining gaps are tiny/unmeasurable or need Jade's taste call, do NOT launch; write the open question instead.
4. If launching: write the next brief next to the old one (same style: start build, report/sheet paths, new tag prefix, ranked gaps with numbers, "measure drawing/before/after, judge vs previous per tag, keep only what wins"), append the house rules from work/claude_tmux_test/common.txt, write a launcher .sh, and start it in a NEW tmux session (never touch other sessions). Launcher patterns:
   - Astra: `codex exec -m gpt-6.2-astra -c model_reasoning_effort=high -c sandbox_mode=danger-full-access "$(cat BRIEF)" 2>&1 | tee -a LOG; echo MARKER_EXIT $? >> LOG` with TMPDIR in its own work folder.
   - Opus/Fable: `export CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS=0; claude -p --model opus|claude-fable-5-2 --permission-mode auto "$(cat BRIEF)" > LOG 2>&1; echo MARKER_EXIT $? >> LOG`.
   One writer per region: don't give two agents the same folder/model files. Check `free -g` (keep headroom) and that the GPU gate exists.
5. Append 2-4 lines to docs/collab_coordinator_state.md (what finished, verdict, what launched: tmux name, brief, log, marker) and commit text only (brief, launcher, state) with message ending "Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>". Do not push.
6. Return to the coordinator (short): verdict on the finished round (2-4 lines, with the key numbers), what's still off, who you launched and why, tmux session name, log path, exit-marker regex, and the sheet path for Jade.

# Handoff: 2026-12-06 evening (coordinator Opus)

A fresh coordinator should read this first, then the top of docs/COORDINATOR_HANDOFF.md, docs/astra_queue.md, and the `character-pipeline` skill (docs/character_pipeline_skill.md). The `character-face-match` skill holds the technical method.

## Where things stand (23:45)

| Character | Pinned build | What today added | Rollback |
|---|---|---|---|
| Jade | **r34x1** | Profile round r32x3 (hair, ear tuck, sideburns, neck tone). r33x6 fixed the turtleneck rim, the 3/4 smile camera, sideburn strands and open-mouth teeth. r34x1 added Astra's aJ21 lid and lash fix at 74-100 deg. | tmp/r34_lead/bak/*_r33x6.* in work/jade_r15 |
| Max | **aw4w** | Profile round r12m3 to r16l8 (jaw, nose, lips, eye cards, Astra aw3i bridge). r17n11 smoothed the neck. r18x5 added the 3-lock temple sideburn, crown clean-up and mouth shelf. aw4w is Astra's far-eye flap and high-front eye fix. | work/max_r1/r19/godot_backup_pre_aw4 plus the checkpoint rollback line |
| Charlie | **p19e3** | Profile round p15x05 to p16g19 (brow, chin, scalp to hairline). p17x01 reworked the cap and the blink eye shell. p18x03 added cap fixes, the neck, cheek shells and Astra's sing corners. p19e3 is Astra's eye hand-over fix. | tmp/p19/charlie_r1_pre_p19.glb in work/charlie_r1 |

All three pass 39/39 primary cells. The faces page (docs/pages/faces_local) shows these pins. Per-step tallies and LPIPS are in docs/COORDINATOR_HANDOFF.md (top) and the checkpoints engine/checkpoints/{jade_char_r15,max_char_r1,charlie_char_r1}.md.

Three characters' Godot projects now carry Astra shaders:
- Charlie: four aE19 shaders;
- Jade: aJ21 runtime.patch;
- Max: aw4 viewer.gd plus paint_eye, paint_lash and paint_skin.

Each install was checked neutral on the previous pin (max diff 0), and each has a backup.

## Running right now
- **Astra** is working on Charlie's fringe and sideburn curl tips (queue items 7 + 9a).
  - Launcher: work/charlie_r1/astra_w_fringe.sh
  - Log: work/charlie_r1/astra.log
  - Exit marker: ASTRA_FRINGE_EXIT
  - Done file: work/charlie_r1/astra_fringe.done
  - Report: work/charlie_r1/ASTRA_FRINGE_REPORT.md

  It runs as a background bash in the coordinator session. If that session is gone, check the log for the exit marker.
- No Opus lead is running.
- The local page server is python http.server on 127.0.0.1:8765, started from .claude/launch.json (config name "pages"). It serves the repo root. Review pages: /docs/pages/faces_local/index.html and /docs/pages/jade_bun_local/index.html.

## Next steps
1. **When Astra's fringe run ends:**
   - Check the log for "usage limit". If it hit one, push-notify Jade with the reset time.
   - Otherwise launch an Opus Charlie lead to judge the aF* candidate against p19e3. Judge at WHOLE-HEAD scale first, then 2x and a 0.5-deg sweep, and deliver only if it wins both.
2. **Then start the next Astra item, one at a time.** Write a prompt file and launcher like work/charlie_r1/astra_w_*.sh. Remaining in-scope items, in suggested order:
   - **10a/10b Jade eyes.** A style shift at L 79-81 deg. The "glossy sphere" eyeball at yaw 40-79 needs a shape fix, not a tone fix: a lid shadow won the crops 38-0 but lost the whole head 1-35.
   - **8 Charlie.** A smile lip-corner notch at yaw 75.
   - **9b Charlie.** A left upper-lid smudge at 66-72 deg.
   - **Max eye leftovers.** An angular far canthus, comb lashes off-axis, and a torn far brow tail at 56-76. These are not yet queued; add them.
   - **11 Charlie right ear is PARKED.** Two Astra ears (aR12, aR210) won the close-ups but lost the whole head (0-29-1 and 1-15-14). Try Fable or a different method next, not a third Astra pass.
3. **After each Astra item,** an Opus lead judges it with fresh position-balanced judges and a whole-head check, then delivers. The coordinator then commits and pushes, refreshes the faces page, and relays the result to Jade.

## Open decisions for Jade
- **Jade's profile jawline.** She called it the low-hanging fruit. Two leads found no visible win: a throat kink, then changes judges couldn't see. Ask her what she sees (too long? soft corner? chin forward? the line into the neck?) and brief a lead with exactly that.
- **Jade's crown hair.** Judges' #1 tell is that it reads as a helmet with stepped edges. The drawings disagree on the crown shape, so it needs her call and a remodel.
- **Jade's collar height.** The profiles want about 28 mm more neck; the 3/4 drawings don't. Candidate r33n9 is kept for her to look at.
- **Jade, other.** R temple hair over the ear top, and the profile lip shape.
- **Max's chin and neck.** The chin outline already fits within 1-2 px. The visible problem is a notched, hard chin edge, which needs more mesh detail. The throat needs a Blender neck remodel. Should a lead take these?
- **Jade's bun v2** (assets/concepts/jade_turn_r2_bun, BUN_RANGE.md, survey weighted to rewind-take-two). The bun centre is at 0.72 H on the upper back of the head. Does Jade accept it as the modelling reference? Pencils: model them from the front and left-profile views.

## Rules Jade set today
- **No hard stops**: leads run until no judged win is in reach.
- **Disk budgets lifted**: the repo is on the 3.6 TB drive.
- **Commit AND push** after each report (approved 2026-12-06). No binaries.
- **Astra queue**: Opus-hard items go to Astra one at a time (docs/astra_queue.md). Approved scope: Charlie anything, Max eyes, Jade eyes. Everything else goes under "Needs Jade's approval".
- **Usage limits**: if Astra or this Claude session hits one, tell Jade (push notification). She can spend resets on either.
- **Image routing**: the ChatGPT plan was upgraded at 17:45 and has no 5-hour limits. gpt-image goes through Codex by default. Use Cloudflare (tools/gen/cf.py) when a call needs many reference images or a newer model.
- **Approvals**: the Max items (sideburn, crown, jaw, throat, mouth leftovers) and Jade's profile jaw/chin geometry are approved, within the 39/39 guard.

## Lessons from today (also in the skills)
- **Whole-head scale is the gate.** Several candidates won close-ups 30-0 or 38-0 and lost the whole head: Charlie's ear twice, Jade's lid shadow, and Astra's eased fringe. Judge the whole head first.
- **Orphan forks.** When a lead stops, its forks keep running. Before launching a cover lead, stop or adopt the old forks. Give every fork a unique tag prefix, and never glob-delete another prefix.
- **Astra's speed.** On the upgraded plan, Astra finished a hard item in 30-60 minutes with a judge-ready pack, and won 4 of 6 items at delivery.

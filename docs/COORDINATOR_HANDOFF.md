# Coordinator handoff (3D characters face-match), 2026-12-05 ~13:30

The coordinator (Opus, main session) runs agent teams on Jade, Max and Charlie's 3D faces and hair, then commits and pushes after each report. Read this first after a context compaction.

## Standing instructions from Jade
- **Goal:** each game-model face indistinguishable (within 1-2%) from its approved turnaround.
  - Turnarounds: assets/concepts/{jade_turn_r2, max_turn_r1, charlie_turn_r1}.
  - Playbook: the skill `character-face-match`. Master copy is docs/character_face_match_skill.md; after editing it, cp it to ~/.claude/skills/character-face-match/SKILL.md.
- **Team:** Fable on Jade, Opus on Max, GPT-6.2-Astra (Codex) on Charlie, and on Max's eyes. It's a team, not a benchmark.
  - Relay every agent's lessons into the skill, the Charlie brief (docs/briefs/charlie_character_r1_facematch_astra.md) and the running agents.
  - Astra's lessons have to be mined from its logs.
- **Ways of working:**
  - Commit and push after each report; no binaries.
  - Use parallel region sub-agents freely.
  - Tell agents they are expert professional character artists.
- **If Astra runs out of usage:** Opus covers Charlie until Astra resumes.
- **Astra full access:** approved for Charlie and for Max's eyes only.
- **Rulings:**
  - No pore grain on Jade; grain is fine on Charlie.
  - Metric bars stay as written. Hair is hair and skin is skin; never paint one onto the other.
  - Jade's ear stays where it is but must look high-fidelity.
  - Max keeps the hair2 (m60) hair.
  - Jade has NO chest locks (hm7n).
  - Profile tone: r24 builds a proper de-light alternative next to q10b's view-gated term; Jade will choose.
- **Jade's latest feedback (13:15):**
  - Jade looks pretty good; the lowest-hanging fruit is her temples just outside the eyes.
  - Big improvements on Max and Charlie.
  - Max's profile hair is not tall enough.

## Pages (file://, refresh)
- **Faces page:** docs/pages/faces_local/index.html. Refresh with tools/update_faces.sh.
  - Pins: docs/pages/faces_local/pin_<char>.txt (jade q10b, max M4, charlie o797).
  - Optional preview_<char>.txt holds "TAG|label".
- **Decisions page:** docs/pages/decisions_3d_local/index.html. Open cards only; edit the CARDS array there. Open: max_crown_key, jade_temple_trade, jade_profile_tone.
- **3D viewer:** docs/pages/jade_char_local/viewer.html.

## Running now
| Who | What | Notes |
|---|---|---|
| Jade hair r12 (Fable) | work/jade_r15/hair3 | Side-bang lock + temple hairline (fixes the temple trade). Delivers hair3_snap_hm8; coordinator merges into the next face round. |
| Max hair r4 | DONE | h4E1 adopted in hair2/hair.blend (picked up by next finish.sh). Crown key h4KE on decision page (max_crown_key). |
| Charlie Opus cover 8 | until 18:00 | Scores Astra's ast80x first (a bounded outline fit that may pass q34_l). Writes OPUS_HANDOFF.md and touches work/charlie_r1/opus_handoff.done. |
| Background bash | starts at 18:15 | Waits for opus_handoff.done, then starts tmux astra-charlie (work/charlie_r1/astra_resume.sh) and, 5 minutes later, astra-max (work/max_r1/astra_eyes_resume.sh). It then waits for ASTRA_EXIT5 / ASTRA_EYES_EXIT2 in the logs. |

## On each report
1. Commit and push.
2. Pin the new build: echo TAG > docs/pages/faces_local/pin_X.txt, then run tools/update_faces.sh.
3. Add new lessons to the skill (insert before the line "- Agents run out of context on long rounds:") and to the Charlie brief (insert before "- Don't wrap metric/run15.py"), then cp the skill.
4. Relay findings to the agents that need them.
5. When a round ends, start the next one from its handoff.
6. If Astra hits its limit, launch an Opus cover. Then:
   - remove opus_handoff.done;
   - bump ASTRA_EXITn in astra_resume.sh;
   - schedule a background resume after the reset time shown in the log.

## Latest builds
| Character | Build | Scores | Agent / recipe |
|---|---|---|---|
| Jade | u5A (r24, shipped; faces-page pin still q10b, preview u5A) | 39/39; front .041 (temple clean, lock pending), 3/4 .043/.051, profiles .050/.070 | r24 recipe in checkpoint. Was q10b | 39/39; front .027, 3/4 .049/.052, profiles .056/.076 | `./final23.sh` + tools/pjtone26.py tail. Hair: l10 shipped; next is hm7n. |
| Max | M4 | 33/39; 3/4 .072/.071 | Recipe in the max checkpoint (r5/merge). Eyes are Astra's. |
| Charlie | o797 | 38/39 | Only q34_l IoU .9686 still fails. |

## Housekeeping
- Disk: ~20 GB free after Jade cleared the blend1 files and caches. Agents are told to stay lean.
- Never delete outside an agent's own scratch without asking Jade.
- GPU lock: /tmp/vibesong-gpu.lock (blocking). Godot must be no_focus with --position 7680,2160.
- Checkpoints: engine/checkpoints/{jade_char_r15, max_char_r1, charlie_char_r1}.md.

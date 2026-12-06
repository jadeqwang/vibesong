# Coordinator handoff (3D characters face-match), 2026-12-05 ~13:30

The coordinator (Opus, main session) runs agent teams on Jade, Max and Charlie's 3D faces and hair, then commits and pushes after each report. Read this first after a context compaction. Overnight plan: docs/OVERNIGHT_SWARM.md (launch a fresh Opus coordinator with it at ~21:50).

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
- **Astra full access:** approved for Charlie, Max's eyes and Jade's eyes (18:13).
- **Rulings:**
  - No pore grain on Jade; grain is fine on Charlie.
  - Metric bars stay as written. Hair is hair and skin is skin; never paint one onto the other.
  - Jade's ear stays where it is but must look high-fidelity.
  - Max keeps the hair2 (m60) hair.
  - Jade has NO chest locks (hm7n).
  - Profile tone: A (view-gated side-view term) chosen 2026-12-05.
- **Jade's latest feedback (13:15):**
  - Jade looks pretty good; the lowest-hanging fruit is her temples just outside the eyes.
  - Big improvements on Max and Charlie.
  - Max's profile hair is not tall enough.

## Pages (file://, refresh)
- **Faces page:** docs/pages/faces_local/index.html. Refresh with tools/update_faces.sh.
  - Pins: docs/pages/faces_local/pin_<char>.txt (jade q10b, max M4, charlie o797).
  - Optional preview_<char>.txt holds "TAG|label".
- **Decisions page:** docs/pages/decisions_3d_local/index.html. Open cards only; edit the CARDS array there. Open: max_profile_balance.
- **3D viewer:** docs/pages/jade_char_local/viewer.html.

## Running now
| Who | What | Notes |
|---|---|---|
| Jade hair r14 | DONE, no win | hm9 stays; hm10 optional variant. |
| Max hair r5 | DONE, not adopted | h5r4 on decision page (max_profile_balance). |
| Charlie Opus cover 9 | until 21:45 | Jade asked. Re-runs ID judge on v810, ear re-judge, grain fineness, iris sliver, sing mouth. Writes OPUS_HANDOFF "Opus cover 9" + opus_handoff.done; too-hard list for Astra. |
| Jade r27 Opus lead | until 21:45 | Eyes at every angle (Astra's orbit diagnosis: doubled iris at yaw 60, muted lashes at 10), then ear/jaw/mouth forks. HANDOFF incl. too-hard list. |
| Max r6 Opus lead | until 21:45 | Eyes at every angle (Astra's 498-view audit), ear 2.4 cm forward, brow smudges, etc. First delivered build includes hair h4E1. |
| Astra | resets 23:16 | Paused. Overnight coordinator gives it ONE too-hard item (see docs/OVERNIGHT_SWARM.md). |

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
| Jade | r26bA (shipped, pinned) | 39/39; front .029, 3/4 .036/.040, profiles .048/.069 | tmp/r26_lead/a.sh + post.sh (hm9 via env). Keep tags r26b, r25d. |
| Max | M4 | 33/39; 3/4 .072/.071 | Recipe in the max checkpoint (r5/merge). Eyes are Astra's. |
| Charlie | v810 | 39/39 | ID judge still finds the render (21/23 on t815); re-run on v810. |

## Housekeeping
- Disk: ~20 GB free after Jade cleared the blend1 files and caches. Agents are told to stay lean.
- Never delete outside an agent's own scratch without asking Jade.
- GPU lock: /tmp/vibesong-gpu.lock (blocking). Godot must be no_focus with --position 7680,2160.
- Checkpoints: engine/checkpoints/{jade_char_r15, max_char_r1, charlie_char_r1}.md.
  - Max crown: one fixed shape; balance the profile by a rounder back/crown, not a camera key.

# walkref_r12: video-model walk-dance REFERENCE clips (for hand-keying + mocap), 2026-11-25

Brief (coordinator): 3-4 x ~5 s clips, static cam, full body, side/3-4 view; >=2 from our shot frame, 1-2 from a photoreal restyle
(incl. solo Jade spin-jump + clean landing). Cap $5. Out: engine/out/review/walkref_r12/ (manifest.json, sheets/), page
docs/pages/walkref_r12_local/index.html (LOCAL, abswitch.js), no commits, no artifact publishing.
## Log
- First frame: 82.2 s frames are back views with heavy overlap; picked half1_r10.mp4 @ 84.6 s (all three full body, front 3/4,
  least overlap) -> ff/ff_ours_84.6.png. Strip of 82-86.4 in scratchpad.
- Providers: CF relay tools/gen/gen.py (seedance-2.5 480p $0.103/s, seedance-2.0 720p $0.15/s, veo-3.1-fast 720p $0.08/s).
  Python .venv/bin/python. Ledger for this round also mirrored into chars3d_r7/gen3d/raw/ledger.json (tag walkref_r12).
- Restyle stills: Codex gpt-image (tmux walkref12codex, job work/job_real.md) -> ff/ff_real_{trio,jade}.png ($0).
- Python for gen.py: /home/jade/Documents/halys-video/.venv/bin/python (has jsonschema). gen.py edit: Kling image_input gets raw base64 like Veo (line 280).
- SUBMITTED A (seedance-2.5 480p 5s, our ff, $0.514) + B (veo-3.1-fast 720p 6s, our ff, $0.48). ids work/jobs.txt. Specs media/gen/specs/walkref_r12_*.json.
  Collect: $PY tools/gen/gen.py collect $(cat engine/out/review/walkref_r12/work/jobs.txt)  (outputs media/gen/<tag>_<id>.mp4)
- Codex REAL_DONE: ff/ff_real_{trio,jade}.png (1536x1024, photoreal, outfits OK) -> cropped 16:9 ff/ff_real_{trio,jade}_169.png.
- SUBMITTED C (klingai/kling-v3 via CF, 5s, sound off, real trio, $0.56) + D (seedance-2.0 720p 5s, real Jade solo spin-jump, $0.75). All 4 ids in work/jobs.txt. Est total $2.30.
- B in: media/gen/walkref_r12_B_ours_veo_1ebe1b5a4f.mp4 (6 s). Sheet sheets/B_ours_veo_v1.jpg. Ledger logged.
- A, C, D in (media/gen/walkref_r12_*.mp4); all 4 logged in ledger (A .514, B .48, C .56, D .75 = $2.30). Sheets sheets/*_v1.jpg. NEXT: review sheets, page.
- Review r1: A weak (clustered/overlapping, feet cropped first 1.7 s, camera drifts). B good (spread out, hat toss, front view). C Kling IGNORED the first
  frame (other people/outfits) but is a clean realistic trio (spread, static, group spin) -> good mocap ref anyway. D Jade tuck jump + ground spins, ok.
- SUBMITTED reroll E (real trio seedance-2.0 720p $0.75) + F (real Jade profile spin-jump seedance-2.0 720p $0.75). ids work/jobs2.txt. Est total $3.80.
- E (seedance-2.0, real trio) ERRORED 7003 User Input Error (not billed). F done ($0.75). Resubmitted E on veo-3.1-fast 720p 6s ($0.48): id in work/jobs3.log.
- clips.json ratings written; build.py -> manifest + page (E pending).
- E veo done ($0.48), ledger logged. Spend $3.53.
- DONE. 6 clips (A,B ours; C,E real trio; D,F real Jade solo). Page docs/pages/walkref_r12_local/index.html (abswitch.js, ?v= buster,
  loop, 0.25x, headless-checked: 6 videos load, switch + label + rate OK). Manifest engine/out/review/walkref_r12/manifest.json, clips/ + sheets/.
  Spend $3.53 of $5 (A .514, B .48, C .56, D .75, F .75, E-veo .48; E-seedance errored, $0). Ledger total now $23.07. Codex images $0.
  Best for (a) hand-key: B (hat toss, last chord, Jade kick), F (jump landing), D (ground spins). Best for (b) mocap: F, E (0-3.3 s), C (other outfits).
  A weak. tools/gen/gen.py: one-line edit (Kling raw base64) -- note Kling still ignored the first frame. Nothing committed.

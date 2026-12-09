# Handoff: COLLAB ears + clothes/bodies (2026-12-07 evening)

> **CLOSED 2026-12-09.** The main coordinator superseded this chain: Max r9/r10 builds on Astra's am90, and Charlie's bodies and clothes run in its c-rounds. Region released in docs/astra_queue.md. What still has value as input: the real collar method (`garm/xmc_collar_real.py`), Fable's neck dock (`neck_fable/`), Fable's guitar arm pose (`guitar_fable/`, best xmgf14; open items: relaxed strum hand, +22 mm toward his left), and Charlie's known-off list in his xcc STATUS.md (best: body `xcc_dnb`, dressed `xcc_dnbw` with WorkBoot; Yamaha only prepped at 1040 mm with logos painted out). If WorkBoot or the Yamaha F310 are used, copy their CC-BY credit lines from each `dl/*/x/license.txt` into docs/credits_models.md (not done yet).


From the collab coordinator (Opus session started 2026-12-07 00:00). Read this first, then `docs/collab_coordinator_state.md` (full log) and each agent's STATUS.md.

Jade's review pages (served at 127.0.0.1:8765):
- **Approvals** (open decisions only): `docs/pages/clothes_approve_local/index.html`
- **Progress** (FYI pictures, newest version only): `docs/pages/clothes_progress_local/index.html`

Briefs: `docs/briefs/ears_collab_2026-12-07.md`, `docs/briefs/clothes_collab_2026-12-07.md`.

## Done
- **Ears.** Both candidates were delivered by the head leads:
  - Charlie **xc09** went into p29x1;
  - Max **xm10** went into r20x1 and onward.
  - The ear region is free.
- **Body references** (`work/body_refs/REPORT.md`, s.1–6). Snow, Rain and Jay were downloaded (CC-BY, Blender Studio) and measured.
  - Root cause of the bad shoulders: every character was fitted onto Jade's r12 skeleton. That folded the shoulder (the "epaulette"), put the chest 5 cm too far forward and made the shoulders 25–35 % too narrow.
  - Fix, approved as **B1**: each character gets its own MPFB skeleton.
- **Sketchfab downloads** (D1, all CC-BY-4.0, credit text in each `license.txt`):
  - Strat: `work/max_r1/tmp/collab_clothes/dl/guitar/strat/x/`
  - WorkBoot: `work/charlie_r1/tmp/collab_clothes/dl/workboot/x/`
  - Yamaha F310: `work/charlie_r1/tmp/collab_clothes/dl/yamaha_f310/x/`
  - Originals are in ~/Downloads. Treat them as untrusted: load with our own scripts only.

## Current candidates (none delivered; pins unchanged: Max r24x1, Charlie p29x1)

| Char | Body | Dressed | State |
|---|---|---|---|
| Max (update: **xmc70** = drawn collar on xmn10, garment head proof passes: masked 39/39, pixels identical above collar; unmasked 37/39. Low-stand xmc71 passes unmasked but reads as a band collar, so rejected. Head drawings DO show collar in q34 rows 660–700) | **xmn10** (Fable). MPFB male on its own rig; neck docked to the head ring through the new MaxNeckTop mesh; head normals carried over the seam. Body primitive is byte-identical to xmc55. 39/39; judges 16/16 against xmc55. | **xmc68** on xmn10. Stripes about 11 across the chest; matte look (needs 3 look entries in `audit/xmc_look.json`); shirt taken in; mid-wash jeans; poly.pizza shoe (CC-BY 3.0). Judges 7/8 against xmc61. **37/39** unmasked; every dressed build fails q34 because of cloth in the head crop (see the head-proof rule below). | Told to: build the drawn collar (shallow V, points down) onto xmn10; straighten the jeans; do the guitar (990 mm, wood retexture, strap, hard-shots hands, Rapier/Jolt strap check, fix the 110 neck folds in the guitar pose). |
| Charlie | **xcc_dnb**. MPFB male on its own rig, docked by neck-ring shape; baked neck texture; 39/39; neck lean 22.5° (drawing 27.4°); shoulders within 1 cm. | Refitting tee/jeans onto dnb. Earlier dressed best on the old body: xcc14. | Told to: round crew neckline at the drawn height; WorkBoot replaces the toigo boots; Yamaha at about 1040 mm with the brand painted out; strap; guitar pose; credits. |

Agents (background subagents of the coordinator session; if gone, relaunch from their RESUME notes):
- **Max clothes (Opus):** `work/max_r1/tmp/collab_clothes/STATUS.md`. Tags xmc*. Recipe: "3c update 7".
- **Max neck (Fable):** `.../collab_clothes/neck_fable/STATUS.md`. Tags xmn*. Finished. Same agent now on the guitar arm pose: `.../collab_clothes/guitar_fable/`, tags xmgf*.
- **Charlie clothes (Opus):** `work/charlie_r1/tmp/collab_clothes/STATUS.md`. Tags xcc*.
- **Body refs (Opus):** `work/body_refs/`. Finished.

## Waiting on Jade
- Nothing. D2 is done: "White Sneakers" by Trinh Nguyen (CC-BY-4.0) is in `work/max_r1/tmp/collab_clothes/dl/sneakers/x/`, and the Max agent has been told. The approvals page has no open decisions.

## In flight at handoff (all candidates, none delivered)
- **Max clothes (Opus):**
  - fit the White Sneakers (decimate, no logos, cream, laces readable);
  - collar: the far leaf flips up in q34 and side views, and the back band sits a bit high;
  - jeans: back to a straight leg (xmc70 went too wide at the hem);
  - guitar, with a helper agent: Strat at 990 mm, wood retexture, strap, hard-shots hands, Rapier/Jolt strap check, cause of the 110 neck folds in the guitar pose.
  - 2026-12-08: xmc97 lost to xmc90 3:1 (flat collar); xmg5 6/5.5 of 10. **Guitar arm pose handed to Fable** (agent a6bcdeb2848526a84, guitar_fable/, tags xmgf*). Opus is rebuilding xmc90's collar by a standard method (library collar or pattern pieces with Blender cloth), plus sleeve stripes and jeans patches.
  - Candidate: **xmc105** (real collar R1, from garm/xmc_collar_real.py: band + leaf settled with Blender cloth; beats xmc90 3:1; 39/39). Next: leaf over the band at the back, narrower points, fix stripe tearing, hem, jeans, sneakers.
  - Previous: **xmc90** (beats xmc70 4:0; standing collar + buttons, curved hem, lace decal; head 39/39 unmasked) + **xmg4** (5/10: strum arm wrong). Next sent: relaxed arms with the forearm over the body, collar at 2/3 height, deeper hem, cleaner sneakers, smaller buttons, strap = Rapier length. If xmg5 fails to beat 6/10, the guitar arm pose goes to Fable.
  - Before that: **xmc87** + **xmg3** (navy strap, guitar decimated). Judges still prefer xmc70 3–1 because the flat collar vanishes at full size; xmg3 scored 6/10 against body_guitar. Next sent: standing collar roll + buttons, curved shirttail, guitar lower at the hip, warmer wood and cream pickguard, strum hand, lace decal.
  - Earlier: **xmc84** + guitar **xmg2** (collar flat, straight jeans, White Sneakers, 39/39 unmasked). Next: navy strap (as drawn), clean sneaker texture, stand-top cloth and heel tab, decimate the guitar to <15 MB, own fold counter (not Fable's), judges. Full audit: `audit/xmc_full_audit.sh TAG` (head proof must use audit/scored.json).
- **Charlie clothes (Opus):**
  - tee and jeans refit onto xcc_dnb (round crew neck at the drawn height);
  - WorkBoot fitting (was mid-fit at handoff, `boots/fitboot.py`);
  - then the Yamaha (about 1040 mm, brand painted out), strap, guitar pose, judges, turntable and ROM.
- Both agents stopped once on the 5 h usage limit and were resumed. If they are gone, relaunch from their STATUS.md RESUME notes.
- **Last pictures for Jade:** progress page v6 (Max xmc70, Max neck xmn10, Charlie neck dnb).

## For the head coordinator (needed before any delivery)
- The new bodies change the **rest pose to an A-pose** and move joint positions; joint names and order are kept. Old shot pose dicts must be converted:
  - Max: `male/xmc_posefix.py`
  - Charlie: the agent's posefix copy
- The head moves when the spine is posed, because the spine pivots are new.
- **New meshes:** MaxBody and MaxNeckTop for Max; CharlieBody for Charlie. Garment scripts need the npz adapters.
- **Charlie proxy-hide** is a viewer patch: `work/charlie_r1/tmp/collab_clothes/patch/viewer_xcc_hide.patch`. Max's matte look entries also need to go into the delivery look.
- **File size:** Max's dressed glb is about 72 MB, and 59 MB of it is the delivered head r24x1 (hair, lash and eye textures). Only the head owner can cut it.
- Spotted outside the collab region:
  - Max: floating skin specks at yaw ±10 (A6);
  - Max: far profile brow card visible from behind at 120° (A10);
  - Charlie: the denim proxy renders charcoal in the default look.

## Head-proof rule for garment builds (coordinator decision, 2026-12-07)
- Every dressed Max build fails the two q34 head cells (LPIPS ~.06–.08), because collar cloth fills the sides of the neck in the head crop. A higher, more drawing-like collar scores worse.
- So for garment builds the head proof is:
  - face and neck-skin pixels identical down to the collar line;
  - 39/39 scored with garment pixels masked out of the crop, using a flat-colour ID mask that covers cloth only.
- Unmasked numbers are reported for the record. The drawn collar wins over the metric.
- The head coordinator should confirm this before any delivery.

## Rules Jade set during this session (in memory)
- Ears: check the joins with the face from every angle first.
- Bodies:
  - stack them centred as on the turnaround;
  - measure against standard references;
  - the body defines the neck: dock the head, never stretch the neck.
- Sheets for Jade: drawing plus the newest candidate only.
- Approvals page: real decisions only.
- If Opus can't solve a hard item, hand it to Fable or Astra (Fable did Max's neck).
- GPU: the other Claude has priority. Every collab render goes through `tools/collab/gpu_yield.sh`.
- Usage reset at 04:30: checkpoint to disk.
- Commit text only, push fast-forward.

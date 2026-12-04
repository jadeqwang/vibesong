# jade_turn_r1: concept turnaround views of half-2 Jade (for the 3D modeller)

Same character as the half-2 concept art (size_chart / battle_stationery / bugs_d2_3d_with_jade), redrawn at modelling angles.
Jade's correction applied: forehead a little taller, full hair volume. Drawings/renders only were sent as references, no photographs.

Model: `openai/gpt-image-2/edit` on fal.ai (quality medium 1024x1024 for heads, high 1536x1024 for the body sheet).
Tested on the front view and rejected: `fal-ai/nano-banana-pro/edit`, `fal-ai/nano-banana-2/edit` (both drift to a Memoji-like face),
`fal-ai/bytedance/seedream/v4.5/edit` (a different girl, brown eyes). Test takes are in `raw/t_front_*.png`.

Naming: `_l` = her nose points to image-left (camera sees HER LEFT side), `_r` = nose points to image-right.
Head views are 1024x1024, light-grey background, even light, no headphones (clear neck and jaw) unless named.
They were scaled/shifted after generation so the top of the hair sits at y=30 and the chin near y=665 (see `raw/_normalise.txt`);
alignment is by eye, good to about 3-5%, so treat overlays as a guide, not as measurements.

| file | what | notes |
|---|---|---|
| head_front.png | front, neutral | MASTER: first reference for every other view |
| head_q34_l.png / head_q34_r.png | three-quarter, neutral | _r is take b (take a was only ~25 degrees) |
| head_profile_l.png / head_profile_r.png | full profile, neutral | mirror-overlay of the two matches closely |
| head_back.png | back of head | centre part, ears just showing |
| head_q34_high.png | 3/4, camera slightly high | reads partly as head tilted down; approximate angle |
| head_q34_low.png | 3/4, camera slightly low | mild; reads partly as head tilted up; approximate angle |
| head_high_front.png | front from about 45 degrees above | parting, hairline and crown volume (not scale-normalised) |
| head_front_blink.png | front, eyes closed | eyelid shape |
| head_front_smile.png / head_q34_smile.png | closed smile | q34 has a slight head tilt |
| head_front_sing.png / head_q34_sing.png | singing open "ah" | q34 eyes glance toward camera |
| head_front_smile_headphones.png | front smile with canon headphones round the neck | closest to the concept look (not scale-normalised) |
| body_turn.png | full body front / 3-4 / side / back, A-pose, canon outfit | 1536x1024; body proportions more realistic than the chibi-ish head sheets (smaller head and eyes) |
| sheet.jpg | contact sheet of all of the above plus the concept crop | |
| refs/ | the reference images sent to the model | concept crops + drawn outfit sheet |
| raw/ | every take as generated, request/result json, _normalise.txt | |
| ledger.json | every call with cost | |

Cost: 20 calls, about $2.01 (4 model-test calls $0.35; 15 gpt-image-2 medium at ~$0.09; 1 high body sheet ~$0.30).
gpt-image-2 on fal is billed by tokens and the key cannot read the usage API, so its per-call prices are estimates;
the exact figure is on the fal dashboard.

Known differences from the concept: in the neutral views the fringe strands at the temples are tidier than the film stills;
profiles show a side-swept lock over the temple; the body sheet's face is slightly more grown-up than the head views.
Tool: work/jade_turn_r1/gen.py, prompts in work/jade_turn_r1/prompts/.

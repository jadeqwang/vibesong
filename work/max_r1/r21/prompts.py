# r21/prompts.py PACK KIND N : write tmp/r21/PACK/PROMPT_{p1,p2}.txt from the r20 prompts VERBATIM (tmp/r21/prompt_src/*_r20.txt), changing only
# pack path / image count / answer file, and (on purpose, subject only) the crop subject for ey (ear -> eyes) and the strip subject for b (yaw -> blink).
import sys
PK, KIND, N = sys.argv[1], sys.argv[2], int(sys.argv[3]); S = '/home/jade/Documents/vibesong/work/max_r1/tmp/r21/prompt_src'
src = {'wh': 'wh_r20', 'ey': 'cr_r20', 't': 'tt_r20', 'b': 'tt_r20'}[KIND]; old = {'wh': ('pk_wha', 'wha', 62), 'ey': ('pk_cr', 'cr', 48), 't': ('pk_tt', 'tt', 7), 'b': ('pk_tt', 'tt', 7)}[KIND]
T = open(f'{S}/{src}.txt').read()
if KIND == 'ey':
    a = "a 2x close-up crop around the ear (where the ear meets the face, hair and neck)"; assert a in T
    T = T.replace(a, "a 2x close-up crop around the eyes (eyes, lids, lashes and brows, and where they meet the skin, the nose and the face outline)")
if KIND == 'b':
    a = "frames every 4 degrees of head yaw (labelled in each frame)"; assert a in T
    T = T.replace(a, "frames of one blink at a fixed head angle, from open (0/8) to fully closed (8/8) (labelled in each frame)")
    a = "which yaw frames"; assert a in T; T = T.replace(a, "which frames")
for p in ('p1', 'p2'):
    t = T.replace(f'tmp/r20/{old[0]}/p1/', f'tmp/r21/{PK}/{p}/').replace(f'({old[2]} images pair00.jpg..pair{old[2]-1:02d}.jpg)', f'({N} images pair00.jpg..pair{N-1:02d}.jpg)')
    t = t.replace(f'tmp/r20/ans/{old[1]}_p1.jsonl', f'tmp/r21/ans/{PK}_{p}.jsonl'); assert f'tmp/r21/{PK}/{p}/' in t and f'{N} images' in t and f'{PK}_{p}.jsonl' in t
    open(f'/home/jade/Documents/vibesong/work/max_r1/tmp/r21/{PK}/PROMPT_{p}.txt', 'w').write(t)
print('ok', PK)

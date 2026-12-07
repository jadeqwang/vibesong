# r27/prompts.py: copy of r26/prompts.py (writes tmp/r27; texts verbatim = r26 = r25 = r23/r21)
# r26/prompts.py (copy of r25/prompts.py, writes tmp/r26; texts verbatim). r25/prompts.py (copy of r24/prompts.py, writes tmp/r25; KIND tf = r24's t prompt (every 2 deg), tp = r21's t prompt verbatim (every 4 deg))
# r24/prompts.py PACK KIND N [RUN..] : write tmp/r24/PACK/PROMPT_<RUN>.txt from r23's prompts VERBATIM (tmp/r23/pk_wha|pk_eya|pk_bla PROMPT_p1, = r21's) for
# wh|ey|b, and for t from r21's turntable prompt (tmp/r21/pk_tt/PROMPT_p1.txt) with only the step changed (every 4 -> every 2 degrees of head yaw).
# Changes only pack path / image count / answer file.
import sys, re
PK, KIND, N = sys.argv[1], sys.argv[2], int(sys.argv[3]); RUNS = sys.argv[4:] or ['p1', 'p2']; W = '/home/jade/Documents/vibesong/work/max_r1'
src = {'wh': 'tmp/r23/pk_wha', 'ey': 'tmp/r23/pk_eya', 'b': 'tmp/r23/pk_bla', 'tf': 'tmp/r21/pk_tt', 'tp': 'tmp/r21/pk_tt'}[KIND]
T = open(f'{W}/{src}/PROMPT_p1.txt').read(); pk0 = src.split('/')[-1]; rr = src.split('/')[1]
m = re.search(r'\((\d+) images pair00\.jpg\.\.pair(\d+)\.jpg\)', T); assert m
if KIND == 'tf': a = 'frames every 4 degrees of head yaw'; assert a in T; T = T.replace(a, 'frames every 2 degrees of head yaw')
for r in RUNS:
    a, c = f'{src}/p1/', f'tmp/{rr}/ans/{pk0}_p1.jsonl'; assert a in T and c in T
    t = T.replace(a, f'tmp/r27/{PK}/{r[:2]}/').replace(m.group(0), f'({N} images pair00.jpg..pair{N-1:02d}.jpg)').replace(c, f'tmp/r27/ans/{PK}_{r}.jsonl')
    open(f'{W}/tmp/r27/{PK}/PROMPT_{r}.txt', 'w').write(t)
print('ok', PK, RUNS)

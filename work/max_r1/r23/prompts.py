# r23/prompts.py PACK KIND N [RUN..] : write tmp/r23/PACK/PROMPT_<RUN>.txt from r21's prompts VERBATIM (same as r22/prompts.py; the r22 judges used these)
# (tmp/r21/pk_wha|pk_eya|pk_bl/PROMPT_p1.txt by kind wh|ey|b), changing only pack path / image count / answer file.
import sys
PK, KIND, N = sys.argv[1], sys.argv[2], int(sys.argv[3]); RUNS = sys.argv[4:] or ['p1', 'p2']; W = '/home/jade/Documents/vibesong/work/max_r1'
src, on = {'wh': ('pk_wha', 42), 'ey': ('pk_eya', 42), 'b': ('pk_bl', 8)}[KIND]
T = open(f'{W}/tmp/r21/{src}/PROMPT_p1.txt').read()
for r in RUNS:
    a, b, c = f'tmp/r21/{src}/p1/', f'({on} images pair00.jpg..pair{on-1:02d}.jpg)', f'tmp/r21/ans/{src}_p1.jsonl'
    assert a in T and b in T and c in T
    t = T.replace(a, f'tmp/r23/{PK}/{r[:2]}/').replace(b, f'({N} images pair00.jpg..pair{N-1:02d}.jpg)').replace(c, f'tmp/r23/ans/{PK}_{r}.jsonl')
    open(f'{W}/tmp/r23/{PK}/PROMPT_{r}.txt', 'w').write(t)
print('ok', PK, RUNS)

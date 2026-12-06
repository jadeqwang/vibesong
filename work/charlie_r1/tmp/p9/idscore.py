"""idscore.py OUTDIR answers.json ({sheet:'A'|'B'}) -> found rate per sheet, per pair (found only if found in both orders), position bias."""
import sys,json,collections
K=json.load(open(sys.argv[1]+'/_secret/key.json'));ans=json.load(open(sys.argv[2]))
hit=0;posA=0;per=collections.defaultdict(list)
for s,k in K.items():
    a=str(ans.get(s,'?')).upper()[:1];posA+=a=='A';ok=a==k['render'];hit+=ok;per[k['pair']].append(ok)
both=sum(all(v) for v in per.values());either=sum(any(v)==True and not all(v) for v in per.values())
print(f'sheets found {hit}/{len(K)} ({hit/len(K):.0%}); pairs found in both orders {both}/{len(per)}, split {either}; answered A {posA}/{len(K)}')
for p,v in sorted(per.items()):
    k=[x for x in K.values() if x['pair']==p][0];print(p,k['view'],k['crop'],v)

"""abscore.py OUTDIR answers.json ({sheetname: 'A'|'B'|'TIE'}) -> per-crop consistent wins."""
import sys,json,collections
key=json.load(open(sys.argv[1]+'/_secret/key.json'));ans=json.load(open(sys.argv[2]))
per=collections.defaultdict(list);posA=0;n=0
for k,v in key.items():
    a=ans.get(k,'?').upper();n+=1;posA+=a=='A'
    per[v['crop']].append(v.get(a,'TIE') if a in 'AB' and a else 'TIE')
tot=collections.Counter()
for c,picks in sorted(per.items()):
    w=picks[0] if len(set(picks))==1 else 'split';tot[w]+=1;print(c,picks,'->',w)
print('TOTAL',dict(tot),'answered A',posA,'of',n)

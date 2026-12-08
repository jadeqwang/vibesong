import json,sys
sets={'A':'handE','B':'patch','C':'shoes','D':'cuff'}
for r in ('r1','r2'):
  for item in open(f'readers/verdicts_{r}.txt').read().strip().split(';'):
    c,v=item.split();k=json.load(open(f'readers/{sets[c[0]]}_key.json'))[f'{r}/card{c[1:]}']
    pick='tie' if v=='TIE' else k[v.lower()];ctl=k['left']==k['right']
    print(r,sets[c[0]],k['view'],f"{k['left']}|{k['right']}",v,'->',pick,'CONTROL' if ctl else '')

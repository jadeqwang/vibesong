"""Use the fitted roll recipe with a broader outer fold and the standing shoulder cap."""
from pathlib import Path
p=Path('../astra_guitar/ag_roll.py')
s=p.read_text()
s=s[:s.index('# Ease the upper sleeve')]+s[s.index('all_faces='):]
s=s.replace('-.018,-.034,-.047','-.023,-.042,-.056').replace('.004,.011,.010,.015,.008','.005,.014,.013,.019,.009')
exec(compile(s,str(p),'exec'))

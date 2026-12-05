"""Save a CPU silhouette check under a tag-specific filename."""
from score import scores,W
import json,sys
tag=sys.argv[1]
r=scores(W.parent/f'build/{tag}_shots.json',W.parent/f'build/{tag}_base.npz',save=False)
print(json.dumps(r,indent=2))

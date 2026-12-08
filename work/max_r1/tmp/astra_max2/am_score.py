"""Run the canonical ah10c head protocol in the local Max audit directory."""
from pathlib import Path
import inspect,sys
root=Path.cwd();body=root.parent/'astra_body'
sys.path.insert(0,str(body))
import ab3_gate
fn=inspect.getsource(ab3_gate.run)
fn=fn.replace("E=HERE/'audit/ab3'","E=root/'audit'").replace("HERE/'audit/ab2/id_cache'","body/'audit/ab2/id_cache'").replace("HERE/f'audit/{tag}/","root/f'audit/{tag}/")
scope=vars(ab3_gate).copy();scope.update(root=root,body=body)
exec(fn,scope);scope['run'](sys.argv[1],False,'both')

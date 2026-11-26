import fs from 'fs';
import { r15SplitLabels } from '../../../../src/core/heromodels/cast_r10.js';
for (const h of ['jade', 'max', 'charlie', 'charlie_nohat']) {
  const A = '/home/jade/Documents/vibesong/engine/assets/cast_r10/'; const m = JSON.parse(fs.readFileSync(A + h + '.json')); const b = fs.readFileSync(A + h + '.bin');
  const p = m.parts.find((q) => q.name === 'head'); const [nx, ny, nz] = p.dims, N = nx * ny * nz, occ = new Uint8Array(N);
  for (let i = 0; i < N; i++) occ[i] = (b[p.occ[0] + (i >> 3)] >> (i & 7)) & 1;
  const lab = r15SplitLabels(h, nx, ny, nz, occ); fs.writeFileSync(`lab_${h}.u8`, lab);
  const cnt = {}; for (const v of lab) cnt[v] = (cnt[v] || 0) + 1; console.log(h, JSON.stringify(cnt));
}

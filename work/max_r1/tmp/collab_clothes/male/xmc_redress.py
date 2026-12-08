# Bring garments dressed on the T-space proxy (xmc_tbody.py + garm/xmc_dress.py) back onto the A-rest build:
# garment verts un-posed by inverse LBS with the proxy's skin matrices (X_A = (sum w M)^-1 X_T, normals likewise), same joints/
# weights; Body triangles hidden by the dress step on the proxy are removed from the build's Body AND MaxBody index lists.
# usage: xmc_redress.py BUILD.glb BUILD_maxbody.npz TBODY_skin.npz DRESSED_T.glb OUT.glb
import sys, numpy as np
D = '/home/jade/Documents/vibesong/work/max_r1/tmp/collab_clothes'
sys.path.insert(0, f'{D}/torso/tools'); import xmc_glb; from xmc_glb import GLB
sys.path.insert(0, f'{D}/male'); import xmc_glbappend2 as ga
xmc_glb.NC['MAT4'] = 16
BUILD, MB, SKN, DT, OUT = sys.argv[1:6]
S = np.load(SKN); Ms = S['Ms']; R24 = '/home/jade/Documents/vibesong/work/max_r1/build/r24x1.glb'
d = GLB(DT); gar, ims = [], []
def img_bytes(g, ii):
    bv = g.J['bufferViews'][g.J['images'][ii]['bufferView']]; o = bv.get('byteOffset', 0); return bytes(g.bin[o:o + bv['byteLength']])
imap = {}
for m in d.J['meshes']:
    if m['name'] not in ('MaxShirt', 'MaxJeans', 'MaxShoes'): continue
    pr = m['primitives'][0]; A = pr['attributes']
    X = d.get(A['POSITION']).astype(float); Nn = d.get(A['NORMAL']).astype(float); UV = d.get(A['TEXCOORD_0']).astype(float)
    J4 = d.get(A['JOINTS_0']).astype(int); W4 = d.get(A['WEIGHTS_0']).astype(float); F = d.get(pr['indices']).reshape(-1, 3)
    Bm = np.einsum('nk,nkij->nij', W4, Ms[J4])                          # blended skin matrix per vertex (A-rest -> T)
    Bi = np.linalg.inv(Bm)
    XA = np.einsum('nij,nj->ni', Bi, np.c_[X, np.ones(len(X))])[:, :3]
    NA = np.einsum('nji,nj->ni', Bm[:, :3, :3], Nn); NA /= np.maximum(np.linalg.norm(NA, axis=1, keepdims=True), 1e-12)
    mat = dict(d.J['materials'][pr['material']]); pbr = dict(mat.get('pbrMetallicRoughness', {}))
    if 'baseColorTexture' in pbr:
        src = d.J['textures'][pbr.pop('baseColorTexture')['index']]['source']
        if src not in imap: imap[src] = len(ims); ims.append((d.J['images'][src].get('name', f'img{src}'), img_bytes(d, src)))
        mat['tex'] = imap[src]
    mat['pbrMetallicRoughness'] = pbr
    gar.append(dict(name=m['name'], V=XA, N=NA, F=F, UV=UV, J=J4, W=W4, material=mat))
    print('REDRESS', m['name'], len(XA), 'max |X_T - X_A| %.3f' % np.linalg.norm(X - XA, axis=1).max())
# hidden triangles: full r24x1 Body list minus what the dressed proxy kept
Ff = GLB(R24); Ffull = Ff.get(Ff.J['meshes'][0]['primitives'][0]['indices']).reshape(-1, 3)
pk = d.J['meshes'][0]['primitives'][0]; kept = d.get(pk['indices']).reshape(-1, 3)
keyf = lambda T: T[:, 0].astype(np.int64) * 10**10 + T[:, 1].astype(np.int64) * 10**5 + T[:, 2]
hidden = np.setdiff1d(keyf(Ffull), keyf(kept)); print('hidden body tris', len(hidden))
g = GLB(BUILD)
def shrink(prim, Fk):
    ai = prim['indices']; full = g.get(ai).reshape(-1).copy(); n = Fk.size; full[:n] = Fk.reshape(-1); full[n:] = 0
    g.put(ai, full.reshape(-1, 1)); g.J['accessors'][ai]['count'] = int(n)
pb = g.J['meshes'][0]['primitives'][0]; Fb = g.get(pb['indices']).reshape(-1, 3); kb = ~np.isin(keyf(Fb), hidden); shrink(pb, Fb[kb])
MBn = np.load(MB)
mbm = [m for m in g.J['meshes'] if m['name'] == 'MaxBody'][0]['primitives'][0]; Fm = g.get(mbm['indices']).reshape(-1, 3)
if 'glb2base' in MBn.files:
    # xmn adapter: MaxBody in MH base topology -> compare triangles by sorted base-index triples; strip faces (-1) never hidden
    g2b = MBn['glb2base']; hb = Ffull[np.isin(keyf(Ffull), hidden)]; hb = np.sort(g2b[hb], 1); hb = hb[(hb >= 0).all(1)]
    fb = MBn['base_idx'][Fm]; ok = (fb >= 0).all(1); fbs = np.sort(np.where(fb < 0, 0, fb), 1)
    km = ~(ok & np.isin(keyf(fbs), keyf(hb)))
else:
    orig = MBn['idx'][MBn['F']]                        # MaxBody rows (pre-tex order) -> original glb triangles
    assert len(Fm) == len(orig); km = ~np.isin(keyf(orig), hidden)
import os as _os
if _os.environ.get('XMC_HIDE_BELOW'):   # xmc84: MaxBody foot tris whose triangulation diagonal differs from the glb Body (no triple match) -> hide by height inside the shoes
    _Pm = g.get(mbm['attributes']['POSITION']); km &= ~(_Pm[Fm][:, :, 1].max(1) < float(_os.environ['XMC_HIDE_BELOW']))
shrink(mbm, Fm[km])
print('Body tris %d -> %d, MaxBody %d -> %d' % (len(Fb), kb.sum(), len(Fm), km.sum()))
tmp = OUT + '.tmp.glb'; g.save(tmp); ga.append(tmp, OUT, gar, images=ims); import os; os.remove(tmp); print('REDRESS ->', OUT)

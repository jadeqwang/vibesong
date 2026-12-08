"""Neck texture bake for the docked CharlieBody (xcc B1, Jade 12-07). Called from male/xcc_rigbody.py with uvres=2.

The CharlieBody triangles of the neck region (y uv_lo..top, |x| < uv_x) are moved into ONE new material JadeSkinPaint_XccNeck
(viewer treats JadeSkinPaint* as skin paint) with their own cylindrical UV, and a texture is baked for it:
  each texel -> point on the new neck (barycentric) -> SOURCE point on Charlie's ORIGINAL surface -> colour of the original
  texture there (JadeSkinPaint / JadeSkinPaint_Neck textures, Charcoal proxy flat colour).
SOURCE point per vertex = lerp(original position of that vertex, cylindrical hit on the original surface (same height and angle
around the neck axis), r), r = 0 at the top of CharlieBody (where it meets the kept head triangles, which still show their
original texture at their original UVs -> colours agree along the shared edges, no hard switch) rising smoothly to 1 over
`blend` metres (default 0.03) downwards. Below that the paint is the original paint at the same height/angle (undistorted).
"""
import json, numpy as np, cv2, trimesh

SRC_MATS = ('JadeSkinPaint', 'JadeSkinPaint_Neck', 'Charlie_Charcoal_Proxy')


def _img(g, tex_index):
    J = g.J; src = J['textures'][tex_index]['source']; im = J['images'][src]; bv = J['bufferViews'][im['bufferView']]
    raw = bytes(g.bin[bv.get('byteOffset', 0):bv.get('byteOffset', 0)+bv['byteLength']])
    return cv2.imdecode(np.frombuffer(raw, np.uint8), cv2.IMREAD_UNCHANGED)


def _lin2srgb(c):
    c = np.clip(c, 0, 1); return np.where(c <= 0.0031308, 12.92*c, 1.055*c**(1/2.4)-0.055)


def _sample(img, uv):
    H, W = img.shape[:2]
    x = np.clip(uv[:, 0]*W-0.5, 0, W-1.001); y = np.clip(uv[:, 1]*H-0.5, 0, H-1.001)
    x0 = x.astype(int); y0 = y.astype(int); fx = (x-x0)[:, None]; fy = (y-y0)[:, None]
    im = img[..., :3].astype(float)
    return (im[y0, x0]*(1-fx)*(1-fy)+im[y0, x0+1]*fx*(1-fy)+im[y0+1, x0]*(1-fx)*fy+im[y0+1, x0+1]*fx*fy)


def bake(g, prims, PP, FF, off, V, NV, F, CB, Vo, P, uvnames, OUT, W=2048, H=512, purev=None):
    import sys
    sys.path.insert(0, '/home/jade/Documents/vibesong/work/charlie_r1/tmp/collab_clothes/dock'); from necklib import neck_loop
    J = g.J; mats = [J['materials'][p['material']]['name'] for p in prims]
    blend = P.get('blend', 0.03); uv_lo, uv_x = P['uv_lo'], P['uv_x']
    # ---- source surface: original positions of the neck-relevant primitives
    ks = [k for k in range(len(prims)) if mats[k] in SRC_MATS]
    Vs = np.vstack([PP[k] for k in ks]); Fs = np.vstack([FF[k]+sum(len(PP[q]) for q in ks[:i]) for i, k in enumerate(ks)])
    fk = np.concatenate([np.full(len(FF[k]), k) for k in ks])
    UV0 = {k: g.get(prims[k]['attributes']['TEXCOORD_0']).astype(float) if 'TEXCOORD_0' in prims[k]['attributes'] else None for k in ks}
    src = trimesh.Trimesh(Vs, Fs, process=False)
    col = {}
    for k in ks:
        pbr = J['materials'][prims[k]['material']].get('pbrMetallicRoughness', {})
        if 'baseColorTexture' in pbr: col[k] = ('tex', _img(g, pbr['baseColorTexture']['index']))
        else:
            c = np.array(pbr.get('baseColorFactor', [1, 1, 1, 1])[:3]); col[k] = ('flat', (_lin2srgb(c)*255)[::-1])   # BGR
    # ---- region triangles of CharlieBody
    V0 = CB['V']; Fall = [f for f, _ in CB['prims']]; Mall = [m for _, m in CB['prims']]
    FC = np.vstack(Fall); MC = np.concatenate([np.full(len(f), m) for f, m in zip(Fall, Mall)])
    top = float(V0[:, 1].max())
    cen = V0[FC].mean(1)
    reg = (V0[FC][:, :, 1].min(1) > uv_lo) & (np.abs(cen[:, 0]) < uv_x) & np.isin(MC, [prims[k]['material'] for k in ks])
    # neck axis centres (z) per height, new and original surfaces
    ys = np.arange(uv_lo-0.01, top+0.011, 0.005)
    def czs(VV, FFF):
        out = []
        for y in ys:
            try: out.append(neck_loop(VV, FFF, y, xmax=0.09)['c'][2])
            except Exception: out.append(np.nan)
        out = np.array(out); ok = ~np.isnan(out); return np.interp(ys, ys[ok], out[ok])
    czn, czo = czs(NV, F), czs(V, F)
    # proxy triangles lying UNDER the neck-paint skin layer in the original (two-layer neck): drop them, else the radial wall
    # collapses both layers onto one surface (z-fight, torn patches)
    kn = [k for k in ks if mats[k] == 'JadeSkinPaint_Neck']; covered = np.zeros(len(FC), bool)
    mpx0 = [prims[k]['material'] for k in ks if mats[k] == 'Charlie_Charcoal_Proxy']
    if kn and mpx0:
        Vn = np.vstack([PP[k] for k in kn]); Fn = np.vstack([FF[k]+sum(len(PP[q]) for q in kn[:i]) for i, k in enumerate(kn)])
        tn = trimesh.Trimesh(Vn, Fn, process=False)
        cand = np.flatnonzero(reg & np.isin(MC, mpx0)); co = Vo[FC[cand]].mean(1)
        oc = np.c_[np.zeros(len(co)), co[:, 1], np.interp(co[:, 1], ys, czo)]; dc = co-oc; rc = np.linalg.norm(dc, axis=1); dc /= rc[:, None]
        loc2, ri2, _ = tn.ray.intersects_location(oc, dc, multiple_hits=True)
        d2 = np.linalg.norm(loc2-oc[ri2], axis=1); cov = np.zeros(len(cand), bool)
        np.logical_or.at(cov, ri2, d2 > rc[ri2]-0.0005)
        covered[cand[cov]] = True
    reg &= ~covered
    rv = np.unique(FC[reg])
    X = V0[rv]; th = np.arctan2(X[:, 0], X[:, 2]-np.interp(X[:, 1], ys, czn))
    org = np.c_[np.zeros(len(X)), X[:, 1], np.interp(X[:, 1], ys, czo)]; dirs = np.c_[np.sin(th), np.zeros(len(X)), np.cos(th)]
    loc, ri, ti = src.ray.intersects_location(org, dirs, multiple_hits=True)
    far = np.full(len(X), -1.0); hit = Vo[rv].copy()
    dd = np.linalg.norm(loc-org[ri], axis=1)
    for a, c, d in zip(ri, loc, dd):
        if d > far[a]: far[a] = d; hit[a] = c
    # r = 0 on CharlieBody verts shared with the kept head triangles (non-pure verts), rising with the surface distance from them
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import dijkstra
    key = np.unique(np.round(V0, 6), axis=0, return_inverse=True)[1].ravel(); K = key.max()+1
    Ek = np.r_[np.c_[key[FC[:, 0]], key[FC[:, 1]]], np.c_[key[FC[:, 1]], key[FC[:, 2]]], np.c_[key[FC[:, 2]], key[FC[:, 0]]]]
    Pk = np.zeros((K, 3)); Pk[key] = V0
    Gr = coo_matrix((np.linalg.norm(Pk[Ek[:, 0]]-Pk[Ek[:, 1]], axis=1)+1e-9, (Ek[:, 0], Ek[:, 1])), shape=(K, K)).tocsr(); Gr = Gr.maximum(Gr.T)
    srcs = np.unique(key[~purev])
    dist_k = dijkstra(Gr, indices=srcs, min_only=True, limit=blend*1.5)
    dv = dist_k[key[rv]]; dv[~np.isfinite(dv)] = blend
    r = np.clip(dv/blend, 0, 1); r = r*r*(3-2*r)
    S = np.zeros((len(V0), 3)); S[rv] = (1-r[:, None])*Vo[rv] + r[:, None]*hit
    # ---- cylindrical UV per region corner (seam at the back centre handled per triangle)
    thv = np.zeros(len(V0)); thv[rv] = th
    Tr = FC[reg]; U = (thv[Tr]+np.pi)/(2*np.pi)
    wrap = (U.max(1)-U.min(1)) > 0.5; U[wrap] = np.where(U[wrap] < 0.5, U[wrap]+1, U[wrap])
    Uc = U/1.1
    Vc = (top+0.002-V0[Tr][:, :, 1])/(top+0.002-uv_lo+0.004)
    UVc = np.stack([Uc, Vc], -1)                          # (t, 3, 2)
    # ---- raster in texel space -> source points
    tex = np.zeros((H, W, 3), np.float32); have = np.zeros((H, W), bool)
    pix_t, pix_b = [], []
    for t in range(len(Tr)):
        Q = UVc[t]*[W, H]
        x0, y0 = np.floor(Q.min(0)-1).astype(int); x1, y1 = np.ceil(Q.max(0)+1).astype(int)
        x0, y0, x1, y1 = max(x0, 0), max(y0, 0), min(x1, W-1), min(y1, H-1)
        if x1 < x0 or y1 < y0: continue
        xs, yy = np.meshgrid(np.arange(x0, x1+1)+.5, np.arange(y0, y1+1)+.5)
        T = np.array([[Q[0, 0]-Q[2, 0], Q[1, 0]-Q[2, 0]], [Q[0, 1]-Q[2, 1], Q[1, 1]-Q[2, 1]]])
        if abs(np.linalg.det(T)) < 1e-12: continue
        l_ = np.einsum('ij,jhw->ihw', np.linalg.inv(T), np.stack([xs-Q[2, 0], yy-Q[2, 1]]))
        b = np.stack([l_[0], l_[1], 1-l_[0]-l_[1]], -1); m = (b >= -0.02).all(-1)
        py, px = np.nonzero(m); pix_t.append(np.c_[py+y0, px+x0, np.full(len(py), t)]); pix_b.append(np.clip(b[py, px], 0, 1))
    PT = np.vstack(pix_t); PB = np.vstack(pix_b); PB /= PB.sum(1, keepdims=True)
    SP = np.einsum('nk,nkj->nj', PB, S[Tr[PT[:, 2]]])
    cp, dist, tid = trimesh.proximity.closest_point(src, SP)
    # away from the head junction: take the OUTERMOST source layer along the radial ray (two-layer neck/shirt: never the inner one)
    Rv = np.zeros(len(V0)); Rv[rv] = r; RP = np.einsum('nk,nk->n', PB, Rv[Tr[PT[:, 2]]])
    oo = np.flatnonzero(RP > 0.99)
    if len(oo):
        oy = SP[oo, 1]; org3 = np.c_[np.zeros(len(oo)), oy, np.interp(oy, ys, czo)]; d3 = SP[oo]-org3; d3[:, 1] = 0
        d3 /= np.maximum(np.linalg.norm(d3, axis=1, keepdims=True), 1e-9)
        l3, r3, t3 = src.ray.intersects_location(org3, d3, multiple_hits=True)
        dd3 = np.linalg.norm(l3-org3[r3], axis=1); best = np.full(len(oo), -1.0); bt = np.full(len(oo), -1); bl = np.zeros((len(oo), 3))
        ordr = np.argsort(dd3)
        for a3, c3, tt3, e3 in zip(r3[ordr], l3[ordr], t3[ordr], dd3[ordr]):
            if e3 < 0.15: best[a3] = e3; bt[a3] = tt3; bl[a3] = c3
        okk = bt >= 0; cp[oo[okk]] = bl[okk]; tid[oo[okk]] = bt[okk]
        dist[oo[okk]] = np.linalg.norm(bl[okk]-SP[oo[okk]], axis=1)
    kk = fk[tid]; bc = trimesh.triangles.points_to_barycentric(Vs[Fs[tid]], cp)
    colr = np.zeros((len(SP), 3))
    for k in np.unique(kk):
        s_ = kk == k
        if col[k][0] == 'flat': colr[s_] = col[k][1]
        else:
            loc_f = Fs[tid[s_]]-sum(len(PP[q]) for q in ks[:ks.index(k)])
            uv = np.einsum('nk,nkj->nj', bc[s_], UV0[k][loc_f]); colr[s_] = _sample(col[k][1], uv)
    tex[PT[:, 0], PT[:, 1]] = colr; have[PT[:, 0], PT[:, 1]] = True
    # pad: grow 8 px so mip/bilinear never reads black
    for _ in range(8):
        nb = cv2.dilate(have.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool) & ~have
        if not nb.any(): break
        blur = cv2.blur(tex*have[..., None], (3, 3)); cnt = cv2.blur(have.astype(np.float32), (3, 3))
        tex[nb] = blur[nb]/np.maximum(cnt[nb, None], 1e-6); have |= nb
    png = cv2.imencode('.png', np.clip(tex, 0, 255).astype(np.uint8))[1].tobytes()
    cv2.imwrite(OUT.replace('.glb', '_neckbake.png'), np.clip(tex, 0, 255).astype(np.uint8))
    # ---- new material (copy of JadeSkinPaint_Neck, own texture appended by glbappend2 at index len(textures))
    mneck = next(m for m in J['materials'] if m['name'] == 'JadeSkinPaint_Neck')
    newm = json.loads(json.dumps(mneck)); newm['name'] = 'JadeSkinPaint_XccNeck'
    newm['pbrMetallicRoughness']['baseColorTexture'] = {'index': len(J.get('textures', []))}
    J['materials'].append(newm); mi = len(J['materials'])-1
    # proxy-paint triangles keep the proxy material class (same name -> same viewer shader + look), with the bake texture
    kpx = [k for k in ks if mats[k] == 'Charlie_Charcoal_Proxy']
    mpx_old = prims[kpx[0]]['material'] if kpx else None
    if mpx_old is not None:
        mpx = json.loads(json.dumps(J['materials'][mpx_old])); pbr = mpx.setdefault('pbrMetallicRoughness', {})
        if 'baseColorTexture' not in pbr: pbr['baseColorFactor'] = [1.0, 1.0, 1.0, pbr.get('baseColorFactor', [1, 1, 1, 1])[3]]
        pbr['baseColorTexture'] = {'index': len(J.get('textures', []))}; mpx['extras'] = {'xcc_neckbake': 1}
        J['materials'].append(mpx); mpi = len(J['materials'])-1
    # review-only variant: shirt-grey texels -> flat review skin (dock/skinreview.py picks it up)
    hsv = cv2.cvtColor(np.clip(tex, 0, 255).astype(np.uint8), cv2.COLOR_BGR2HSV).astype(float)
    skm = (hsv[..., 1]/255 > 0.25) & have
    C = np.median(tex[skm], 0) if skm.any() else np.array([120., 160., 210.])
    a_ = cv2.GaussianBlur((~skm).astype(np.float32), (0, 0), 2)[..., None]
    cv2.imwrite(OUT.replace('.glb', '_neckbake_skin.png'), np.clip(tex*(1-a_)+C*a_, 0, 255).astype(np.uint8))
    json.dump(dict(fill_bgr=[float(x) for x in C]), open(OUT.replace('.glb', '_neckbake_skin.json'), 'w'))
    # ---- rebuild CharlieBody: region triangles get per-corner vertices with the bake UV
    tri_idx = np.flatnonzero(reg); n0 = len(V0); corners = Tr.reshape(-1)
    newV = np.vstack([V0, V0[corners]]); newN = np.vstack([CB['N'], CB['N'][corners]])
    newJ = np.vstack([CB['J'], CB['J'][corners]]); newW = np.vstack([CB['W'], CB['W'][corners]])
    newUV = np.vstack([CB['UV'], UVc.reshape(-1, 2)])
    newUVS = {nm: np.vstack([CB['UVS'][nm], CB['UVS'][nm][corners]]) for nm in uvnames}
    prim_tris = {}
    for t in np.flatnonzero(~reg & ~covered): prim_tris.setdefault(int(MC[t]), []).append(FC[t])
    cidx = (n0+np.arange(3*len(Tr))).reshape(-1, 3)
    # shader class per triangle by its baked content: any real skin share -> skin paint shader, shirt-only -> proxy class
    hs_ = cv2.cvtColor(np.clip(colr[None], 0, 255).astype(np.uint8), cv2.COLOR_BGR2HSV)[0].astype(float)
    sk_ = hs_[:, 1]/255 > 0.25; nt_ = np.bincount(PT[:, 2], minlength=len(Tr)); ns_ = np.bincount(PT[:, 2], weights=sk_, minlength=len(Tr))
    ispx = (ns_ < 0.15*np.maximum(nt_, 1)) if mpx_old is not None else np.zeros(len(Tr), bool)
    # skin islands not connected to the head junction (inner-layer samples poking through the shirt) -> shirt
    nisl = 0
    if mpx_old is not None:
        from scipy.sparse.csgraph import connected_components
        sk_t = np.flatnonzero(~ispx); kt = key[Tr[sk_t]]
        ee = np.r_[np.c_[kt[:, 0], kt[:, 1]], np.c_[kt[:, 1], kt[:, 2]]]; Gt = coo_matrix((np.ones(len(ee)), (ee[:, 0], ee[:, 1])), shape=(K, K))
        ncc, lab = connected_components(Gt, directed=False); lt = lab[kt[:, 0]]
        good = np.unique(lt[V0[Tr[sk_t]][:, :, 1].max(1) > top-0.02]); bad = sk_t[~np.isin(lt, good)]
        if len(bad):
            shirt = np.median(colr[~sk_], 0) if (~sk_).any() else np.array([60., 60., 60.])
            pm = np.isin(PT[:, 2], bad); tex[PT[pm, 0], PT[pm, 1]] = shirt; ispx[bad] = True; nisl = len(bad)
            png = cv2.imencode('.png', np.clip(tex, 0, 255).astype(np.uint8))[1].tobytes()
            cv2.imwrite(OUT.replace('.glb', '_neckbake.png'), np.clip(tex, 0, 255).astype(np.uint8))
            hsv2 = cv2.cvtColor(np.clip(tex, 0, 255).astype(np.uint8), cv2.COLOR_BGR2HSV).astype(float); skm2 = (hsv2[..., 1]/255 > 0.25) & have
            a2_ = cv2.GaussianBlur((~skm2).astype(np.float32), (0, 0), 2)[..., None]
            cv2.imwrite(OUT.replace('.glb', '_neckbake_skin.png'), np.clip(tex*(1-a2_)+C*a2_, 0, 255).astype(np.uint8))
    prim_tris[mi] = list(cidx[~ispx])
    if ispx.any(): prim_tris[mpi] = list(cidx[ispx])
    CBn = dict(name='CharlieBody', V=newV, N=newN, J=newJ, W=newW, UV=newUV, UVS=newUVS,
               prims=[(np.array(f), m) for m, f in prim_tris.items()])
    rep = dict(mode='bake', region_tris=int(reg.sum()), top=round(top, 4), blend=blend, texels=int(len(SP)),
               max_src_dist_mm=round(float(dist.max())*1000, 2), p95_src_dist_mm=round(float(np.percentile(dist, 95))*1000, 2),
               wrap_tris=int(wrap.sum()), proxy_class_tris=int(ispx.sum()), dropped_covered=int(covered.sum()), skin_islands_to_shirt=int(nisl))
    print('NECKBAKE', json.dumps(rep))
    return CBn, png, rep

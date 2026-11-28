// (engine_gltf, 2026-11-26) OPT-IN ?gltf=v1 (render.js --gltf v1, with --cast r10 --pants v1 --walk mix --phys r15): the bake-off's rigged
// glTF cast (bakeoff/common -> assets/cast_gltf/ via tools/gltf_cast/sync.sh) replaces the r10 voxel statues in the act3 turn walk-dance
// (81.6-86.4). Port of bakeoff/godot/scripts/hero.gd (Godot v2), layer by layer, in three.js:
//   clips      song clip (60 fps, t0 81.4) + an in-place walk loop from the take clip before tA, 0.3 s smoothstep cross-fade (AnimationMixer,
//              times set by hand: every frame is a pure function of song time t)
//   root       rigid yaw + translation least-squares fit of the clip's hips travel onto the engine hips path (scene_82_86.json); no stride scaling
//   jump       Jade's flight: hips height on the ballistic curve (g 9.81, takeoff speed from the planned 0.40 s hang; landing = where it meets
//              the ground) instead of the clip, 0.12 s hand-back after landing (hero.gd uses a Godot CharacterBody3D for the same curve)
//   legs       analytic two-bone IK: ankle clamped above ground + rest ankle height, planted feet locked (timemap contacts), knee pole = clip knee
//   springs    Spring_* chains: VRM-style spring bones (stiffness 1.2 / hems 2.0, drag 0.4, gravity 0.3, end extended 8 cm), precomputed at 120 Hz
//   guitar     prop glb strapped in the chest frame (hero.gd _guitar_offset), sway spring (3 Hz, <= 3 cm), arm IK to grip_neck / strum stroke
//              (timemap strum z), Charlie's hat throw path (84.68-85.32)
// Everything stateful (springs, foot locks, strap sway) is simulated once at load on a 120 Hz grid from 81.4 and looked up per call, so
// motion-blur sub-frames and out-of-order renders give the same pose. All maths in metres in the hero's own frame (node detached from the
// engine scene while posing), then the frame is scaled by engine_units_per_m into the engine world. Without the param nothing here runs.
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { setupGuitar2, guitarWant2, guitarAndHands2 } from './cast_gltf_guitar.js';   // ?gltf=v2: godot_fix_guitar hero.gd port
import { setupGuitar3, guitarAndHands3 } from './cast_gltf_guitar3.js';   // (guitar_natural) ?gltf=v3 = v2 + natural playing
import { loadFret, setupFret, poseFret } from './cast_gltf_fret.js';   // (fret_hold) ?fret=hold: static chord hand (assets/fret/; QA-only without the flag)

import { GLTF_RAW, GLTF_BASE, castParam } from './cast_gltf_preset.js';   // (v7) ?gltf=v7 = preset: v6 + strap v2 + carriage vB2 + fret hold
export const GLTF_CAST = GLTF_RAW;
const CLIP = { jade: 'jade_walkjump', max: 'max_walkstrum', charlie: 'charlie_walkstrum' };
const LOOPW = { jade: [0.1667, 1.2917], max: [1.25, 2.7917], charlie: [1.25, 2.75] };
// (walk_weight) ?gltf=v4 = v3 + Max/Charlie walk from real mocap (100STYLE Monk_FW, CC BY 4.0; engine/checkpoints/walk_weight.md):
// clips <hero>_walkreal{,_song}.glb + timemap_<hero>_walkreal.json (take in song time, steps every 2nd beat, tA before 81.4 = no pre-tA loop)
const V6 = GLTF_BASE === 'v6';   // (mc_wings_p13) ?gltf=v6 = v5 + Max/Charlie jacket/shirt wings fix (max_w.glb, charlie_w.glb: also Charlie's cleaned P13 hair, default) (checkpoints/mc_wings_p13.md)
const V5 = GLTF_CAST === 'v5' || V6;   // (jade_wings) ?gltf=v5 = v4 + Jade's armpit/"bat wing" jacket fix: jade_w.glb + jade_walkjump_w clips (checkpoints/jade_wings.md)
const V4 = GLTF_CAST === 'v4' || V5, REAL = (h) => V4 && h !== 'jade';
if (V4) { for (const h of ['max', 'charlie']) { CLIP[h] = h + '_walkreal'; LOOPW[h] = [0.5, 2.1]; } }
const CHARF = { jade: V5 ? 'jade_w' : 'jade', max: V6 ? 'max_w' : 'max', charlie: V6 ? 'charlie_w' : 'charlie' };
if (V5) CLIP.jade = 'jade_walkjump_w';
const GUITAR = { max: 'strat', charlie: 'acoustic' };
// (carriage) ?carriage=<tag> (with v4+): Max/Charlie walk clips with an upper-body player-carriage layer, from /assets/carriage/<hero>_walkreal_<tag>{,_song}.glb
// (same timemap as v4; arms still from the guitar layer). Opt-in only. checkpoints/carriage.md
const CARR = castParam('carriage');   // (v7) implied vB2 by ?gltf=v7; ?carriage=none = off
const G = 9.81, SONG_T0 = 81.4, RATE = 120, SIM0 = 81.4, SIM1 = 86.7, FADE = 0.3, RELEASE = 0.1, REACH_MIN = 0.55;
const V3 = () => new THREE.Vector3(), Q4 = () => new THREE.Quaternion();
// (?gltf=v2) formation spread while the trio starts bunched (81.6-82.9: Max's Strat neck went 11 cm into Charlie, Jade 6 cm into Charlie):
// world-metre offsets (road runs +x, lanes z), full until SPREAD_T[0], eased out by SPREAD_T[1]; feet stay locked through it (leg IK)
const SPREAD = { max: [0, 0, 0.22], charlie: [0, 0, -0.10], jade: [0.06, 0, 0.12] }, SPREAD_T = [84.3, 84.9];
const smooth01 = (x) => { x = Math.min(1, Math.max(0, x)); return x * x * (3 - 2 * x); };
const fposmod = (a, b) => ((a % b) + b) % b;

let loading = null;
/** fetch + parse the glTF cast once (no-op unless ?gltf=) */
export function loadCastGltf(base = '/assets/cast_gltf/') {
  if (!GLTF_CAST) return Promise.resolve(null);
  return (loading ||= (async () => {
    const L = new GLTFLoader(); const t0 = performance.now();
    const glb = (f) => L.loadAsync(base + f + '?v=' + Date.now());
    const js = async (f) => (await fetch(base + f, { cache: 'no-store' })).json();
    const D = { SJ: await js('scene_82_86.json'), heroes: {}, props: {} };
    await Promise.all(['jade', 'max', 'charlie'].map(async (h) => {
      const cg = (f) => (CARR && REAL(h)) ? L.loadAsync('/assets/carriage/' + f.replace('_walkreal', '_walkreal_' + CARR) + '?v=' + Date.now()) : glb(f);
      const [ch, song, take, tm] = await Promise.all([glb(CHARF[h] + '.glb'), cg(CLIP[h] + '_song.glb'), cg(CLIP[h] + '.glb'), js('timemap_' + h + (REAL(h) ? '_walkreal' : '') + '.json')]);
      D.heroes[h] = { scene: ch.scene, song: song.animations[0], take: take.animations[0], tm };
    }));
    await Promise.all(Object.values(GUITAR).map(async (g) => { D.props[g] = (await glb(g + '.glb')).scene; }));
    D.fret = await loadFret(undefined, V4 ? CARR : null);   // (v7) pose solved against the carriage layer's shoulders if cast.json has one   // (fret_hold)
    console.log(`[engine] [gltf cast] loaded ${Object.keys(D.heroes).join(', ')} + ${Object.keys(D.props).join(', ')} in ${(performance.now() - t0).toFixed(0)} ms`);
    return D;
  })());
}

// ------------------------------------------------------------------ small maths helpers (metre frame = the hero node's parent frame)
const _m = new THREE.Matrix4(), _q = Q4(), _q2 = Q4(), _v = V3(), _v2 = V3();
const wpos = (o, out = V3()) => out.setFromMatrixPosition(o.matrixWorld);
const wquat = (o, out = Q4()) => { o.matrixWorld.decompose(_v, out, _v2); return out; };
/** rotate bone o by the world-space delta rotation dq (keeps its children's local poses) */
function rotWorld(o, dq) {
  const pw = o.parent ? wquat(o.parent, Q4()) : Q4(); const w = wquat(o, Q4());
  o.quaternion.copy(pw.invert().multiply(dq.clone().multiply(w))); o.updateMatrixWorld(true);
}
/** set bone o's world rotation */
function setWorldQuat(o, q) { const pw = o.parent ? wquat(o.parent, Q4()) : Q4(); o.quaternion.copy(pw.invert().multiply(q)); o.updateMatrixWorld(true); }
/** analytic two-bone IK (a -> b -> c) to target, bend plane through pole; keepEnd: c keeps its world rotation */
function twoBoneIK(A, B, C, target, pole, keepEnd) {
  const qc = keepEnd ? wquat(C, Q4()) : null;
  const a = wpos(A), b = wpos(B), c = wpos(C);
  const lab = a.distanceTo(b), lbc = b.distanceTo(c);
  const d0 = target.clone().sub(a); const d = Math.min(Math.max(d0.length(), Math.abs(lab - lbc) + 1e-4), lab + lbc - 1e-4);
  const dir = d0.lengthSq() > 1e-12 ? d0.normalize() : b.clone().sub(a).normalize();
  const pv = pole.clone().sub(a); const perp = pv.sub(dir.clone().multiplyScalar(pv.dot(dir)));
  if (perp.lengthSq() < 1e-10) perp.copy(b).sub(a).sub(dir.clone().multiplyScalar(b.clone().sub(a).dot(dir))); perp.normalize();
  const cosA = Math.min(1, Math.max(-1, (lab * lab + d * d - lbc * lbc) / (2 * lab * d))), sinA = Math.sqrt(1 - cosA * cosA);
  const bW = a.clone().add(dir.clone().multiplyScalar(cosA * lab)).add(perp.clone().multiplyScalar(sinA * lab));
  rotWorld(A, Q4().setFromUnitVectors(b.clone().sub(a).normalize(), bW.clone().sub(a).normalize()));
  const b2 = wpos(B), c2 = wpos(C), tgt = a.clone().add(dir.clone().multiplyScalar(d));
  rotWorld(B, Q4().setFromUnitVectors(c2.sub(b2).normalize(), tgt.sub(b2).normalize()));
  if (qc) setWorldQuat(C, qc);
}

// ------------------------------------------------------------------ one hero
export class GltfHero {
  /** D = loadCastGltf() result; mkMat(oldMaterial) -> engine material for the hero */
  constructor(id, D, mkMat) {
    const H = D.heroes[id]; this.id = id; this.SJ = D.SJ; this.tm = H.tm; this.U = D.SJ.engine_units_per_m;
    this.ground = D.SJ.ground_y_m || 0; this.tA = +H.tm.tA; this.presentFrom = D.SJ.heroes[id].present_from_s;
    this.outer = new THREE.Group(); this.outer.name = 'gltf_' + id; this.outer.scale.setScalar(this.U);   // engine world <- metres
    this.outer.userData.GH = this;   // (QA dumper: tools/gltf_cast/dump_gltf.mjs)
    this.node = new THREE.Group(); this.node.name = 'gltf_node_' + id;   // = hero.gd's hero node (metre frame; attached after setup)
    this.model = H.scene; this.node.add(this.model);
    this.mkMat = mkMat; this.v2 = GLTF_CAST === 'v2' || GLTF_CAST === 'v3' || V4; this.v3 = GLTF_CAST === 'v3' || V4; this.B = {}; this.rest = {};
    this.model.traverse((o) => { if (o.isBone) { this.B[o.name] = o; this.rest[o.name] = { p: o.position.clone(), q: o.quaternion.clone() }; }
      if (o.isMesh) { o.castShadow = o.receiveShadow = true; o.frustumCulled = false; o.material = mkMat(o.material); if (String(o.name).startsWith('hair_hatless')) o.visible = false; } });   // charlie_hair: shown by cast_gltf_guitar.js cap() (v2) only
    this.mixer = new THREE.AnimationMixer(this.model);
    this.song = H.song; this.hipsSong = this.song.tracks.find((k) => k.name === 'Hips.position');
    this.loop = this._inplaceLoop(H.take);
    this.aSong = this.mixer.clipAction(this.song); this.aLoop = this.mixer.clipAction(this.loop);
    for (const a of [this.aSong, this.aLoop]) { a.play(); a.setEffectiveTimeScale(0); }
    this.springRoots = Object.keys(this.B).filter((n) => n.startsWith('Spring_') && !this.B[n].parent.name.startsWith('Spring_'));
    this._fitRoot(); this._ankleRef();
    if (GUITAR[id] && D.props[GUITAR[id]]) { if (this.v2) { setupGuitar2(this, D.props[GUITAR[id]]); if (this.v3) setupGuitar3(this); } else this._setupGuitar(D.props[GUITAR[id]]); }
    if (this.guitar) this.fret = setupFret(this, D.fret);   // (fret_hold)
    if (id === 'jade' && this.tm.marks?.takeoff != null) this._setupJump();
    this._simulate();
    this.outer.add(this.node);
  }

  // ---------------------------------------------------------------- clips
  _inplaceLoop(take) {
    const a = take.clone(); const ht = a.tracks.find((k) => k.name === 'Hips.position'); const [w0, w1] = LOOPW[this.id];
    const ev = (tr, t) => V3().fromArray(tr.createInterpolant().evaluate(t));
    const p0 = ev(ht, w0), p1 = ev(ht, w1); this.loopV = p1.clone().sub(p0).divideScalar(w1 - w0); this.loopV.y = 0;
    const s0 = ev(this.hipsSong, 0);
    const T = ht.times, Vv = ht.values = ht.values.slice();
    for (let k = 0; k < T.length; k++) { const lx = p0.x + this.loopV.x * (T[k] - w0), lz = p0.z + this.loopV.z * (T[k] - w0);
      Vv[k * 3] = Vv[k * 3] - lx + s0.x; Vv[k * 3 + 2] = Vv[k * 3 + 2] - lz + s0.z; }
    a.name = this.id + '_loop'; return a;
  }
  songHips(t) { return V3().fromArray(this.hipsSong.createInterpolant().evaluate(Math.min(Math.max(t - SONG_T0, 0), this.song.duration))); }
  _evalAnim(t) {
    let w = Math.min(1, Math.max(0, (t - this.tA) / 0.3)); w = w * w * (3 - 2 * w);
    const [l0, l1] = LOOPW[this.id];
    this.aSong.time = Math.min(Math.max(t - SONG_T0, 0), this.song.duration - 1e-4); this.aSong.setEffectiveWeight(w);
    this.aLoop.time = l0 + fposmod(t - (this.presentFrom - 0.05), l1 - l0); this.aLoop.setEffectiveWeight(1 - w);
    this.mixer.update(0);
  }
  // ---------------------------------------------------------------- root placement (hero.gd _fit_root)
  _fitRoot() {
    const pl = REAL(this.id) && this.tm.walk_weight?.place;   // (walk_weight v4) clip already follows the v3 world track: place it, no fit
    if (pl) { this.model.quaternion.identity(); this.model.position.set(pl[0], 0, pl[1]); this.fit = { yawDeg: 0, maxDev: 0, n: 0, placed: true };
      console.log(`[engine] [gltf cast] ${this.id} v4 placed at ${pl[0].toFixed(3)}, ${pl[1].toFixed(3)} (no root fit)`); return; }
    const A = [], Bp = [];
    for (const r of this.SJ.heroes[this.id].hips_xz_30fps) { const tt = r[0]; if (r[1] == null || tt < this.tA + 0.3 || tt > 86.38) continue;
      const h = this.songHips(tt); A.push([h.x, h.z]); Bp.push([r[1], r[2]]); }
    const ca = [0, 0], cb = [0, 0]; for (let i = 0; i < A.length; i++) { ca[0] += A[i][0]; ca[1] += A[i][1]; cb[0] += Bp[i][0]; cb[1] += Bp[i][1]; }
    ca[0] /= A.length; ca[1] /= A.length; cb[0] /= A.length; cb[1] /= A.length;
    let sxx = 0, sxy = 0; for (let i = 0; i < A.length; i++) { const a = [A[i][0] - ca[0], A[i][1] - ca[1]], b = [Bp[i][0] - cb[0], Bp[i][1] - cb[1]];
      sxx += a[0] * b[0] + a[1] * b[1]; sxy += a[0] * b[1] - a[1] * b[0]; }
    const th = Math.atan2(sxy, sxx), c = Math.cos(th), s = Math.sin(th);
    const tr = [cb[0] - (ca[0] * c - ca[1] * s), cb[1] - (ca[0] * s + ca[1] * c)];
    this.model.quaternion.setFromAxisAngle(new THREE.Vector3(0, 1, 0), -th); this.model.position.set(tr[0], 0, tr[1]);
    let err = 0; for (let i = 0; i < A.length; i++) { const x = A[i][0] * c - A[i][1] * s + tr[0], z = A[i][0] * s + A[i][1] * c + tr[1]; err = Math.max(err, Math.hypot(x - Bp[i][0], z - Bp[i][1])); }
    this.fit = { yawDeg: th * 180 / Math.PI, maxDev: err, n: A.length };
    console.log(`[engine] [gltf cast] ${this.id} root fit yaw ${this.fit.yawDeg.toFixed(1)} deg, max dev from engine path ${err.toFixed(2)} m over ${A.length}`);
  }
  _ankleRef() {
    let miny = 1e9; this.node.updateMatrixWorld(true);
    for (let k = 0; k < 200; k++) { this._evalAnim(SONG_T0 + this.song.duration * k / 199); this.node.updateMatrixWorld(true);
      for (const s of ['Left', 'Right']) miny = Math.min(miny, wpos(this.B[s + 'Foot']).y); }
    this.restAnkleY = miny;
  }
  // ---------------------------------------------------------------- jump (hero.gd _setup_jump / _physics_process: ballistic, exact)
  _setupJump() {
    const mk = this.tm.marks; const tk = +mk.takeoff, plan = +mk.landing;
    const v0 = G * (plan - tk) / 2, y00 = 0.002;   // hero.gd launches the body 2 mm above the floor
    const land = tk + (v0 + Math.sqrt(v0 * v0 + 2 * G * y00)) / G;
    this.jump = { tk, plan, v0, y00, land, y0: this.songHips(tk).y };
    this.jump.lastD = this.jump.y0 + this._jumpDy(land) - this.songHips(land).y;
    console.log(`[engine] [gltf cast] jade physics landing at ${land.toFixed(4)} (plan ${plan}, bar 84.352)`);
  }
  _jumpDy(t) { const J = this.jump, u = t - J.tk; return Math.max(0, J.y00 + J.v0 * u - 0.5 * G * u * u); }
  _applyJump(t) {
    const J = this.jump; if (!J || t < J.tk) return; const hp = this.B.Hips.position;
    if (t <= J.land) hp.y = J.y0 + this._jumpDy(t);
    else if (t < J.land + 0.12) hp.y += J.lastD * (1 - smooth01((t - J.land) / 0.12));
  }
  // ---------------------------------------------------------------- legs (hero.gd _feet)
  inContact(side, t) { const C = this.tm.contacts[side === 'Left' ? 'left' : 'right']; for (const c of C) if (t >= c[0] && t <= c[1]) return true; return t < this.tA; }
  _legTargets(t) {
    const out = {};
    for (const s of ['Left', 'Right']) {
      const ank = wpos(this.B[s + 'Foot']), kn = wpos(this.B[s + 'Leg']), hip = wpos(this.B[s + 'UpLeg']);
      const tgt = ank.clone(); tgt.y = Math.max(tgt.y, this.ground + this.restAnkleY);
      const planted = t >= this.tA + FADE && this.inContact(s, t) && (ank.y - this.ground - this.restAnkleY) < 0.03;   // (hero.gd: t >= tA; after the cross-fade here)
      const u = ank.clone().sub(hip).normalize(); const fp = hip.clone().add(u.clone().multiplyScalar(kn.clone().sub(hip).dot(u)));
      let o = kn.clone().sub(fp); if (o.length() < 0.01) o = V3().set(0, 0, 1).applyQuaternion(wquat(this.model)).multiplyScalar(0.05);
      out[s] = { tgt, planted, pole: kn.clone().add(o.normalize().multiplyScalar(0.5)) };
    }
    return out;
  }
  _solveLegs(L) { for (const s of ['Left', 'Right']) twoBoneIK(this.B[s + 'UpLeg'], this.B[s + 'Leg'], this.B[s + 'Foot'], L[s].tgt, L[s].pole, true); }
  // ---------------------------------------------------------------- guitar (hero.gd _setup_guitar / _guitar_offset / _guitar_and_hands)
  _setupGuitar(src) {
    this.guitar = src; this.guitar.name = 'gltf_guitar_' + this.id; this.node.add(this.guitar);
    this.gpts = {}; this.guitar.traverse((o) => { if (o !== this.guitar && !o.isMesh) this.gpts[o.name] = o; });
    this.guitar.traverse((o) => { if (o.isMesh) { o.castShadow = o.receiveShadow = true; } });
    this.strum = this.tm.strum || null;
    // guitar pose in the chest frame from its empties (top +Z in its file, neck along strum -> grip_neck)
    const gs = this.gpts.strum ? this.gpts.strum.position.clone() : V3(), gn = this.gpts.grip_neck ? this.gpts.grip_neck.position.clone() : V3().set(0.5, 0, 0);
    const neckL = gn.clone().sub(gs).normalize(); let faceL = V3().set(0, 0, 1); faceL.sub(neckL.clone().multiplyScalar(faceL.dot(neckL))).normalize();
    const Lb = new THREE.Matrix4().makeBasis(neckL, neckL.clone().cross(faceL), faceL);
    const up = { max: 22, charlie: 18 }[this.id] * Math.PI / 180, fw = { max: 25, charlie: 30 }[this.id] * Math.PI / 180;
    const neckC = V3().set(Math.cos(up) * Math.cos(fw), Math.sin(up), Math.cos(up) * Math.sin(fw));
    let faceC = V3().set(0, 0, 1).applyAxisAngle(V3().set(0, 1, 0), -12 * Math.PI / 180); faceC.sub(neckC.clone().multiplyScalar(faceC.dot(neckC))).normalize();
    const Cb = new THREE.Matrix4().makeBasis(neckC, neckC.clone().cross(faceC), faceC);
    const R = Cb.clone().multiply(Lb.clone().transpose());
    const strumC = V3().set(-0.06, -0.28, { max: 0.16, charlie: 0.17 }[this.id]);
    this.gOff = R.clone().setPosition(strumC.sub(gs.applyMatrix4(R)));
  }
  _chestFrame() {
    const s1 = wpos(this.B.Spine1), nk = wpos(this.B.Neck), la = wpos(this.B.LeftArm), ra = wpos(this.B.RightArm);
    const y = nk.sub(s1).normalize(); const x = la.sub(ra); x.sub(y.clone().multiplyScalar(x.dot(y))).normalize(); const z = x.clone().cross(y).normalize();
    return new THREE.Matrix4().makeBasis(x, y, z).setPosition(wpos(this.B.Spine2));
  }
  strumAt(t) {
    const S = this.strum; if (!S || !S.z) return Math.sin(2 * Math.PI * 2 * t) * 0.5;
    const z = S.z, t0 = S.t0 ?? this.tm.song_range[0], rate = S.rate ?? this.tm.rate; const f = Math.min(Math.max((t - t0) * rate, 0), z.length - 1.001); const i = Math.floor(f);
    return z[i] + (z[i + 1] - z[i]) * (f - i);
  }
  _guitarWant() { return this._chestFrame().multiply(this.gOff); }
  _placeGuitar(want, lag) {   // want / lag in the metre frame; the guitar is a child of the hero node
    want.elements[12] += lag.x; want.elements[13] += lag.y; want.elements[14] += lag.z;
    _m.copy(this.node.matrixWorld).invert().multiply(want).decompose(this.guitar.position, this.guitar.quaternion, this.guitar.scale); this.guitar.updateMatrixWorld(true); }
  _handTargets(t) {
    const C = this._chestFrame(); const e = C.elements; const X = V3().set(e[0], e[1], e[2]), up = V3().set(e[4], e[5], e[6]), fwd = V3().set(e[8], e[9], e[10]);
    const gp = (n) => this.gpts[n] ? wpos(this.gpts[n]) : wpos(this.guitar);
    const grip = gp('grip_neck'), la = wpos(this.B.LeftArm);
    const L = { tgt: grip, pole: la.clone().add(grip).multiplyScalar(0.5).sub(up.clone().multiplyScalar(0.4)).sub(fwd.clone().multiplyScalar(0.1)) };
    const sp = gp('strum'); const ge = this.guitar.matrixWorld.elements; const gup = V3().set(ge[4], ge[5], ge[6]).normalize();
    const stroke = sp.clone().add(gup.multiplyScalar(this.strumAt(t) * 0.06)).add(fwd.clone().multiplyScalar(0.04));
    const ra = wpos(this.B.RightArm); let poleR = ra.clone().add(sp).multiplyScalar(0.5).sub(up.clone().multiplyScalar(0.3)).sub(fwd.clone().multiplyScalar(0.25));
    let tgt = stroke; const hm = this.tm.marks?.hat_main;
    if (this.id === 'charlie' && hm) {   // hat throw: off the strings, wind up by the right ear, release chest-front, back on the strings
      const [w0, w1] = hm.window, rel = hm.release;
      if (t > w0 && t < w1) {
        const head = wpos(this.B.Head), right = X.clone().negate();
        const wind = head.clone().add(right.clone().multiplyScalar(0.22)).add(up.clone().multiplyScalar(0.08)).sub(fwd.clone().multiplyScalar(0.05));
        const release = head.clone().sub(up.clone().multiplyScalar(0.15)).add(fwd.clone().multiplyScalar(0.45)).add(right.clone().multiplyScalar(0.1));
        if (t < rel) { const k = smooth01((t - w0) / (rel - w0)); tgt = stroke.clone().lerp(wind, k);
          poleR = ra.clone().sub(up.clone().multiplyScalar(0.2)).add(right.clone().multiplyScalar(0.35)).sub(fwd.clone().multiplyScalar(0.1)); }
        else { const k2 = smooth01((t - rel) / (w1 - rel)), k1 = smooth01((t - rel) / 0.12); tgt = wind.clone().lerp(release, k1).lerp(stroke, k2);
          poleR = ra.clone().sub(up.clone().multiplyScalar(0.3)).add(right.clone().multiplyScalar(0.25)); }
      }
    }
    return { Left: L, Right: { tgt, pole: poleR } };
  }
  _solveArms(t) { const T = this._handTargets(t);
    for (const s of ['Left', 'Right']) {   // never fold the arm shut: target at least REACH_MIN x arm length from the shoulder (hero.gd's wind-up point sits ~on it)
      const a = wpos(this.B[s + 'Arm']), len = a.distanceTo(wpos(this.B[s + 'ForeArm'])) + wpos(this.B[s + 'ForeArm']).distanceTo(wpos(this.B[s + 'Hand']));
      const d = T[s].tgt.clone().sub(a); if (d.length() < REACH_MIN * len) T[s].tgt = a.clone().add(d.setLength(REACH_MIN * len)); }
    for (const s of ['Left', 'Right']) twoBoneIK(this.B[s + 'Arm'], this.B[s + 'ForeArm'], this.B[s + 'Hand'], T[s].tgt, T[s].pole, false); }
  // ---------------------------------------------------------------- springs (hero.gd SpringBoneSimulator3D settings, VRM-style verlet)
  _springChains() {
    const chains = [];
    for (const r of this.springRoots) { const js = []; let b = this.B[r];
      while (b) { js.push(b); b = b.children.find((c) => c.isBone && c.name.startsWith('Spring_')); }
      const hem = r.includes('Hem');
      chains.push({ js: js.map((o, i) => { const ch = js[i + 1]; const axis = ch ? ch.position.clone() : V3().set(0, 0.08, 0); const len = axis.length();
        return { o, rest: o.quaternion.clone(), axis: axis.normalize(), len, cur: null, prev: null }; }), stiff: hem ? 2.0 : 1.2, drag: 0.4, grav: 0.3 });
    }
    return chains;
  }
  _springStep(chains, dt) {
    for (const C of chains) for (const J of C.js) {
      const o = J.o; o.quaternion.copy(J.rest); o.updateMatrixWorld(true);
      const head = wpos(o); const pq = wquat(o.parent); const restW = pq.clone().multiply(J.rest); const dirRest = J.axis.clone().applyQuaternion(restW);
      if (!J.cur) { J.cur = head.clone().add(dirRest.clone().multiplyScalar(J.len)); J.prev = J.cur.clone(); }
      const next = J.cur.clone().add(J.cur.clone().sub(J.prev).multiplyScalar(1 - C.drag)).add(dirRest.clone().multiplyScalar(C.stiff * dt))
        .add(V3().set(0, -1, 0).multiplyScalar(C.grav * dt));
      next.sub(head).normalize().multiplyScalar(J.len).add(head);
      J.prev.copy(J.cur); J.cur.copy(next);
      setWorldQuat(o, Q4().setFromUnitVectors(dirRest, next.clone().sub(head).normalize()).multiply(restW));
    }
  }
  // ---------------------------------------------------------------- base pose (everything that is a pure function of t)
  _base(t) {
    this._evalAnim(t);
    this.node.position.copy(this.loopV).applyQuaternion(this.model.quaternion).multiplyScalar(Math.min(t - this.tA, 0));
    if (this.v2 && SPREAD[this.id] && !REAL(this.id)) { const w = 1 - smooth01((t - SPREAD_T[0]) / (SPREAD_T[1] - SPREAD_T[0])); this.node.position.add(V3().fromArray(SPREAD[this.id]).multiplyScalar(w)); }
    this._applyJump(t);
    this.node.updateMatrixWorld(true);
  }
  /** precompute the stateful layers on the 120 Hz grid: foot locks, strap sway, spring rotations */
  _simulate() {
    const n = Math.round((SIM1 - SIM0) * RATE) + 1, dt = 1 / RATE;
    const lock = { Left: null, Right: null }, rel = { Left: null, Right: null }; this.locks = { Left: new Array(n), Right: new Array(n) }; this.rels = { Left: new Array(n), Right: new Array(n) };
    const chains = this._springChains(); this.springNames = chains.flatMap((C) => C.js.map((J) => J.o.name)); this.springQ = new Float32Array(n * this.springNames.length * 4);
    this.gLag = new Float32Array(n * 3); const lag = V3(), lagV = V3(); const w0 = 2 * Math.PI * 3;
    for (let i = 0; i < n; i++) {
      const t = SIM0 + i * dt; this._base(t);
      const L = this._legTargets(t);
      for (const s of ['Left', 'Right']) { if (L[s].planted) { if (!lock[s]) lock[s] = V3().set(L[s].tgt.x, 0, L[s].tgt.z); } else { if (lock[s]) rel[s] = { p: lock[s], t }; lock[s] = null; }
        this.locks[s][i] = lock[s]; this.rels[s][i] = rel[s]; }
      if (this.guitar) { const want = wpos({ matrixWorld: this.v2 ? guitarWant2(this) : this._guitarWant() }); if (i === 0) lag.copy(want);
        lagV.add(lag.clone().sub(want).multiplyScalar(-w0 * w0).sub(lagV.clone().multiplyScalar(2 * w0)).multiplyScalar(dt)); lag.add(lagV.clone().multiplyScalar(dt));
        const lc = lag.clone().sub(want); if (lc.length() > 0.03) lc.setLength(0.03); lc.toArray(this.gLag, i * 3); }
      this._springStep(chains, dt);
      let k = 0; for (const C of chains) for (const J of C.js) { J.o.quaternion.toArray(this.springQ, (i * this.springNames.length + k) * 4); k++; }
    }
    this.nSim = n;
  }
  /** pose at song time t (call with the node's frame current); hatless: hide Charlie's cap (the engine's boomerang hat is in the air) */
  pose(t, { hatless = false } = {}) {
    const parent = this.node.parent; parent.remove(this.node);
    this._base(t);
    const f = Math.min(Math.max((t - SIM0) * RATE, 0), this.nSim - 1.001), i = Math.floor(f), w = f - i;
    const L = this._legTargets(t);
    for (const s of ['Left', 'Right']) {   // planted: ankle x/z locked (height = clamped clip ankle: no snap on engage); released: 0.1 s ease back to the clip
      if (L[s].planted) { const lk = this.locks[s][i] || this.locks[s][i + 1]; if (lk) { L[s].tgt.x = lk.x; L[s].tgt.z = lk.z; } }
      else { const r = this.rels[s][i + 1]; if (r && t < r.t + RELEASE) { const k = smooth01((t - r.t) / RELEASE); L[s].tgt.x = r.p.x + (L[s].tgt.x - r.p.x) * k; L[s].tgt.z = r.p.z + (L[s].tgt.z - r.p.z) * k; } } }
    this._solveLegs(L);
    const lag = this.guitar ? V3().fromArray(this.gLag, i * 3).lerp(V3().fromArray(this.gLag, (i + 1) * 3), w) : null;
    if (this.guitar && this.v3 && this.P3) guitarAndHands3(this, t, lag, hatless);
    else if (this.guitar && this.v2) guitarAndHands2(this, t, lag, hatless);
    else if (this.guitar) { this._placeGuitar(this._guitarWant(), lag); this._solveArms(t); }
    if (this.fret) poseFret(this);   // (fret_hold) after the guitar layer: static chord hand (?fret=hold only)
    const m = this.springNames.length;
    for (let k = 0; k < m; k++) { const o = this.B[this.springNames[k]]; _q.fromArray(this.springQ, (i * m + k) * 4); _q2.fromArray(this.springQ, ((i + 1) * m + k) * 4); o.quaternion.slerpQuaternions(_q, _q2, w); }
    const cap = this.B.Spring_Cap1; if (cap && !this.v2) cap.scale.setScalar(hatless ? 1e-4 : 1);
    this.node.updateMatrixWorld(true);
    parent.add(this.node);
  }
}

/** build the three heroes under `parent` (engine world group); mkMat(old) -> engine hero material */
export function buildGltfCast(D, parent, mkMat) {
  const H = {}; for (const id of ['jade', 'max', 'charlie']) { H[id] = new GltfHero(id, D, mkMat); parent.add(H[id].outer); H[id].outer.visible = false; }
  return H;
}

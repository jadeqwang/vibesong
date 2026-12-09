// Exercise the actual engine wrist IK, finger pose and QA collection for two Charlie chords.
// Place the shoulder at the production solve's recorded mean origin in the guitar frame.
import fs from "node:fs";
import path from "node:path";
import {fileURLToPath} from "node:url";
const here = path.dirname(fileURLToPath(import.meta.url));
const root = path.resolve(here, "../../../../../..");
const engine = path.join(root, "engine");
globalThis.location = {search: "?gltf=v7"};
const THREE = await import(path.join(engine, "node_modules/three/build/three.module.js"));
const {setupFret, poseFret, fretSamples} = await import(path.join(engine, "src/core/heromodels/cast_gltf_fret.js"));
const read = f => JSON.parse(fs.readFileSync(f,"utf8"));
const assets = path.join(engine, "assets/fret");
const instrument = read(path.join(assets, "guitars.json")).acoustic;
const chords = read(path.join(assets, "chords.json"));
const vec = xyz => new THREE.Vector3().fromArray(xyz);
function loadRig(file) {
    const fd = fs.openSync(file);
    const header = Buffer.alloc(20);
    fs.readSync(fd, header, 0, 20, 0);
    const chunk = Buffer.alloc(header.readUInt32LE(12));
    fs.readSync(fd, chunk, 0, chunk.length, 20);
    fs.closeSync(fd);
    const doc = JSON.parse(chunk.toString());
    const scene = new THREE.Group();
    const B = {};
    const objects = doc.nodes.map(n => {
        const b = new THREE.Bone();
        if (n.matrix) new THREE.Matrix4().fromArray(n.matrix).decompose(b.position, b.quaternion, b.scale);
        else {
            if (n.translation) b.position.fromArray(n.translation);
            if (n.rotation) b.quaternion.fromArray(n.rotation);
            if (n.scale) b.scale.fromArray(n.scale);
        }
        b.name = n.name;
        B[n.name] = b;
        return b;
    });
    doc.nodes.forEach((n,i) => (n.children || []).forEach(j => objects[i].add(objects[j])));
    doc.scenes[doc.scene || 0].nodes.forEach(n => scene.add(objects[n]));
    scene.updateMatrixWorld(true);
    return {scene, B, id:"charlie", guitar:new THREE.Group(),
            armLen: {Left:[B.LeftForeArm.position.length(),B.LeftHand.position.length()]}};
}
function sample(file, pose, shoulderFrame) {
    const hero = loadRig(file);
    const shoulder = hero.B.LeftArm.getWorldPosition(new THREE.Vector3());
    hero.scene.position.copy(vec(shoulderFrame).sub(shoulder));
    hero.scene.updateMatrixWorld(true);
    hero.fret = setupFret(hero, {poses: {charlie:pose}});
    if (!hero.fret.on) throw new Error("v7 fret hold inactive");
    poseFret(hero);
    const points = fretSamples(hero);
    const wristError = 1000 * hero.B.LeftHand.getWorldPosition(new THREE.Vector3()).distanceTo(vec(pose.hand.p));
    const fingers = {};
    for (const [finger,[str, fret]] of Object.entries(chords[pose.chord].fingers)) {
        const tip = points.filter((_,i) => hero.fret.labels[i] === "tip_"+finger);
        const zmin = Math.min(...tip.map(p => p.z));
        const weights = tip.map(p => Math.exp(-(p.z-zmin)/0.0015));
        const sum = weights.reduce((a,b) => a+b,0);
        const center = new THREE.Vector3();
        tip.forEach((p,i) => center.addScaledVector(p, weights[i]/sum));
        const fx = n => instrument.nut_x - instrument.scale*(1 - 2**(-n/12));
        const xMin = fx(fret)+0.002, xMax = fx(fret)+0.7*(fx(fret-1)-fx(fret));
        const s = instrument.strings[str];
        fingers[finger] = 1000 * Math.hypot(Math.max(0,center.x-xMax,xMin-center.x),center.y-s.y,center.z-(s.z_top-0.0004));
    }
    return {points, fingers, wristError};
}

const [candidate,outFile] = process.argv.slice(2);
const native = path.join(engine,"assets/cast_gltf/charlie_w.glb");
const frames = read(path.join(here,"tmp/ref.json")).S;
const out = {shoulder_frames:frames.length,chords:{}};
for (const chord of ["A5","C"]) {
    const name = "pose_charlie_acoustic_"+chord+".json";
    const source = read(path.join(assets,name)), fitted = read(path.join(here,name));
    out.chords[chord]={};
    for (const [label,file,pose] of [["native",native,source],["original_on_candidate",candidate,source],["fitted",candidate,fitted]]) {
        const errors = frames.map(frame => sample(file,pose,frame));
        const p95 = a => {
            const ordered = a.toSorted((a,b)=>a-b);
            const i=.95*(ordered.length-1), j=Math.floor(i), k=Math.ceil(i);
            return ordered[j] + (ordered[k]-ordered[j])*(i-j);
        };
        const tipErrors={};
        for (const finger of Object.keys(errors[0].fingers)) tipErrors[finger]=p95(errors.map(r=>r.fingers[finger]));
        out.chords[chord][label]={sample_count:errors[0].points.length,
            wrist_error_max_mm:Math.max(...errors.map(r=>r.wristError)),tip_p95_mm:tipErrors,
            worst_pressing_tip_p95_mm:p95(errors.map(r=>Math.max(...Object.values(r.fingers))))};
    }
}
fs.writeFileSync(outFile,JSON.stringify(out,null,2)+"\n");

"""Refit each arm to its instrument contact frame, then solve the three fret pads."""
import json
from pathlib import Path

import numpy as np
import trimesh
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation
from xmg_rig import Rig, q2eul, eul2q
import xmg_guitar as guitar
import xmg_place as place
from ab_build import primitive
import xmc_skel

base = '../astra_max3/build/am59'
doc = json.loads(Path(base + '_pose.json').read_text())
old = Rig(base + '.glb', meshes=['MaxBody','GuitarPick'])
rig = Rig('build/am60_base.glb', meshes=['MaxBody','GuitarPick'])
p = doc['pose']
old_pose = p.copy()
q0, x0 = old.fk(p)
g = rig.g
m = rig.M['MaxBody']
F = m['F']
orig = old.skin('MaxBody', p)
dominant = np.array(rig.names)[m['J'][np.arange(len(orig)), m['W'].argmax(1)]]
T = place.T_of(doc['place'])

def unit(v):
    return v / np.linalg.norm(v)

def align(a,b):
    a,b=unit(a),unit(b)
    return Rotation.from_quat(np.r_[np.cross(a,b), 1+a@b])

contacts = {}
for finger, string, fret in [('Index',3,2),('Middle',5,2),('Ring',4,3)]:
    faces = F[np.char.startswith(dominant, 'LeftHand'+finger)[F].all(1)]
    mesh = trimesh.Trimesh(orig, faces, process=False)
    u = np.linspace(guitar.FEAT['fret_u'][fret]+.001,guitar.FEAT['fret_u'][fret-1]-.001,75)
    line = place.apply(T,np.array([guitar.string_point(string,t) for t in u]))
    near,dist,idx = trimesh.proximity.closest_point(mesh,line)
    k = np.argmin(dist)
    tri = faces[idx[k]]
    bary = trimesh.triangles.points_to_barycentric(orig[tri][None],near[k,None])[0]
    target = line[k] + .00012*place.R_of(doc['place'])[:,2]
    contacts[finger] = (tri,bary,target)

# A wrist shift of (1 - hand scale) times the wrist-contact offset
# keeps each grasp centered on the same point. Retain hand orientation.
for side in ['Left','Right']:
    arm,elbow,hand = [side+k for k in ['ArmFret','ForeArm','Hand']]
    Q,X = rig.fk(p)
    anchor = np.mean([row[2] for row in contacts.values()],axis=0) if side=='Left' else doc['pick_frame']['grip']
    wrist = x0[hand] + .08*(anchor-x0[hand])
    ray = unit(wrist-X[arm])
    distance = np.linalg.norm(wrist-X[arm])
    upper,fore = [np.linalg.norm(v) for v in (X[elbow]-X[arm],X[hand]-X[elbow])]
    along = (upper**2-fore**2+distance**2)/(2*distance)
    center = X[arm]+along*ray
    guide = x0[elbow]-center
    if side=='Right':
        guide += np.array([0,0,.014])
    aim = center + np.sqrt(upper**2-along**2)*unit(guide-ray*(ray@guide))
    qa = align(X[elbow]-X[arm],aim-X[arm])*Q[arm]
    qe = align(X[hand]-X[elbow],wrist-aim)*Q[elbow]
    p[arm] = q2eul(Q[rig.parent[arm]].inv()*qa)
    p[elbow] = q2eul(qa.inv()*qe)
    p[hand] = q2eul(qe.inv()*q0[hand])

from swivel import clear
clear(rig,p,doc["place"],F,dominant)

# Fit each contact on the actual weighted pad triangle. Retain the original
# flexion and roll with a minimum-angle correction on the proximal joints.
for finger,(tri,bary,target) in contacts.items():
    bones = ['LeftHand'+finger+str(i) for i in (1,2)]
    angles = np.array([p[b] for b in bones])
    def residual(delta):
        for b,row in zip(bones,angles+delta.reshape(2,3)):
            p[b] = row.tolist()
        mats = rig.mats(p)
        mixed = np.einsum('ij,ijkm->ikm',m['W'][tri],mats[m['J'][tri]])
        pos = np.einsum('ijk,ik->ij',mixed[:,:3],np.c_[m['P'][tri],np.ones(3)])
        return np.r_[1000*(bary@pos-target), .009*delta]
    sol=least_squares(residual,np.zeros(6),xtol=1e-9)
    print(finger,residual(sol.x)[:3])

# Rebind the rigid, full-sized plectrum about its original playing position.
name='GuitarPick'
j=rig.bi['RightHandIndex3']
M=rig.mats(p)[j]; oldM=old.mats(old_pose)[j]
att=primitive(g,name)['attributes']
origpick=old.skin(name,old_pose)
g.put(att['POSITION'],(origpick-M[:3,3])@M[:3,:3])
g.put(att['NORMAL'],old.g.get(primitive(old.g,name)['attributes']['NORMAL'])@oldM[:3,:3].T@M[:3,:3])

G=xmc_skel.node_globals(g.J)
clip=next(c for c in g.J['animations'] if c['name']=='Max Guitar Hold')
modified={n for n in p if p[n]!=old_pose[n]}
for ch in clip['channels']:
    i=ch['target']['node'];node=g.J['nodes'][i];n=node['name']
    if n in modified and ch['target']['path']=='rotation':
        world=Rotation.from_matrix(G[i][:3,:3])
        local=Rotation.from_quat(node.get('rotation',[0,0,0,1]))
        quat=(local*world.inv()*eul2q(p[n])*world).as_quat()
        g.put(clip['samplers'][ch['sampler']]['output'],np.array([quat,quat]))
g.save('build/am60_fit.glb')
Path('build/am60_pose.json').write_text(json.dumps(doc,indent=1))
for mode in ['match','eyes','detail','gaze_hold']:
    shots=json.loads(Path(f'../astra_max3/audit/am59_{mode}.json').read_text())
    for shot in shots:
        for n in modified: shot['pose'][n]=p[n]
    Path(f'audit/am60_{mode}.json').write_text(json.dumps(shots))

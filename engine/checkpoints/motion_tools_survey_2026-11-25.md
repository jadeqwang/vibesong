# Motion tools on fal.ai: survey (2026-11-25)

Research only. Nothing was generated and nothing was spent. The endpoint list came from the free `api.fal.ai/v1/models` search; details came from each model's llms.txt page.

Prior work (engine/checkpoints/motion.md, motion_r2.md): we already retarget mocap with a direction-based retargeter (`tools/motion/mocap_extract.mjs`, using the UAL glb clips), and the old rig had visemes, blinks and lip sync. So any new skeletal clip only needs to become a glb. The r9d lesson was that generated restyles drift the faces.

## Ranked options

1. **HY-Motion text-to-motion** (`fal-ai/hunyuan-motion`, plus `/fast`)
   - Turns a prompt into 0.5 to 12 s of FBX, or JSON motion data.
   - Price: $0.08 per call.
   - Skeleton: SMPL-H, 22 joints, no fingers. This comes from the paper; fal's page does not state it.
   - Plug-in: convert FBX to glb, then run the existing `mocap_extract.mjs` with an SMPL-H bone map.
   - Risk: generic motion, not choreography. Beat sync would be on us.
2. **Hyper3D rigging** (`hyper3d/rigging`)
   - Takes any mesh and returns a skinned GLB or FBX.
   - Price: $0.20 per call.
   - Accepts a `custom` hierarchy of up to 256 bones, so it could use our own joint tree.
   - `animation_urls` takes up to 10 FBX clips and retargets them onto the mesh.
   - Plug-in: rig the source Hunyuan or Meshy GLB, then voxelize or skin our voxels by its weights. Smooth weights would fix the knee and hip seam.
   - Risk: the guitar fused to the hands, and loose clothes.
3. **Meshy rigging** (`fal-ai/meshy/rigging`, `/multi-animation`)
   - Takes a humanoid GLB and returns a rigged GLB or FBX.
   - Skeletons: mixamo, ue5, unity, rigify and others, with optional fingers.
   - Comes with walk and run clips, and a library of 697 preset animations.
   - Price: $0.20 per call, plus $0.12 per clip.
   - Risk: it requires "clearly defined limbs". The prop and the chibi proportions may fail with a 422, and fingers often fail.
4. **Video to mocap**
   - fal has no video-to-SMPL endpoint. `fal-ai/sam-3/3d-body` works on one image at a time ($0.02, MHR parameters), so it gives jittery per-frame poses.
   - For K-pop reference dances, run open-source **GVHMR** or **WHAM** locally (needs a GPU) to get SMPL, then retarget as in option 1.
5. **Face and video restyle** (lowest priority)
   - Every fal lipsync model is 2D video-to-video: `fal-ai/sync-lipsync/v3`, `latentsync`, `musetalk`. They would repaint the voxel faces.
   - Better: port the visemes and blinks we already had in motion_r2 onto cast_r10.
   - Restyles exist: `minimax/h3-max/3d-to-video` ($0.05–0.16/s, photoreal-leaning) and `fal-ai/kling-video/v3/pro/motion-control` ($0.168/s, image plus reference dance video). Same risk as r9d: faces, guitars and backgrounds drift between clips.

## Cheap first experiment (about $0.40)

1. Run 3–5 HY-Motion prompts ("energetic K-pop chorus dance, arms overhead", "bouncy walk-dance") at $0.08 each.
2. Convert the FBX to glb with Blender, add an SMPL-H map to `mocap_extract.mjs`, and play the clips on Jade's cast_r10 rig next to the hand-keyed walk-dance.
3. If the motion reads well, try Hyper3D custom-hierarchy rigging ($0.20) on one source GLB to fix the seam.

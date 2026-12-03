# Mixamo/Rokoko download agent checkpoint

- 2026-12-03 16:32:31 started; added dl/ to bakeoff/free_mocap/.gitignore; dirs dl/{mixamo,rokoko}
- 2026-12-03 16:37:35 Mixamo: logged in as Jade, character X Bot. Settings confirmed persisting: FBX Binary, Without Skin, 30 fps, keyframe reduction none.
  Download order (files moved from ~/Downloads by mtime order into dl/mixamo/batch1/<slug>.fbx):
  1 guitar_playing ("Guitar Playing: Playing A Guitar") MOVED; 2 guitar_playing_bass ("Playing The Bass Guitar") MOVED;
  3 jade_raise_the_roof; 4 jade_around_the_world (non-loop)
- 2026-12-03 16:42:58 downloaded+moved so far: charlie_just_listening.fbx charlie_moonwalk_hiphop.fbx charlie_side_to_side.fbx charlie_slide_hiphop.fbx group_maraschino_step.fbx group_shim_sham_v1.fbx group_shopping_cart.fbx group_silly_twist.fbx guitar_playing_bass.fbx guitar_playing.fbx jade_around_the_world.fbx jade_house_dance_v2.fbx jade_northern_soul.fbx jade_raise_the_roof.fbx jade_rockette_kick.fbx jade_running_man.fbx jade_samba_funky_pocoto.fbx jade_shimmy.fbx 
- 2026-12-03 16:52:07 Mixamo batch done: 42 clips in dl/mixamo/batch1. Next: licence quotes, Rokoko.
- 2026-12-03 16:56:04 Licence quotes verified on-site: Adobe community Mixamo FAQ (ML training only exclusion), helpx FAQ (royalty free incl. films), Adobe General Terms s.17(C) (no use of content/output to create/train/test/improve ML/AI). Rokoko ToS 5.1/5.3/5.4 verified.
- 2026-12-03 16:56:04 Rokoko: BLOCKED for me. Every free pack (club venue, 6 free dance animations, etc.) is behind a sign-up popup (first/last name, email, company size, 3D tool, checkbox "consent to receiving email marketing and agree to the privacy policy"). Motion Library free assets need the Rokoko Studio desktop app (install). Neither allowed for me -> Jade.
- 2026-12-03 16:56:04 Browser tab closed. Running Blender fbxinfo (durations) on dl/mixamo/batch1.
- 2026-12-03 16:57:27 wrote manifest.json + docs/research/mixamo_rokoko_picks_2026-12-03.md (durations pending Blender, queued on GPU lock behind other agents' renders). Note: free-mocap r2 agent is already converting dl/mixamo/batch1 (out/mx_conv.sh).
- 2026-12-03 17:01:01 durations filled (FBX LocalStop parse; Blender queue too long, job cancelled). Docs + manifest final. DONE.

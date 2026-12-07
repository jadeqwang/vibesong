# Max clothes + guitar: library candidates (DRAFT, not yet in docs/credits_models.md)

Date: 2026-12-07. Web research only: nothing paid, nothing bought, no account sign-ups. Only free preview thumbnails were fetched, to look at the candidates.

How licences were verified:
- **MakeHuman (MH):** the forum and per-asset `makehumancommunity.org/node/NNNN` pages are offline (404; the forum moved to Discord). Each asset's licence is therefore quoted from the official asset-pack page on `static.makehumancommunity.org/assets/assetpacks/<pack>.html`, which lists a licence per asset. Pack zips use the `_cc0` / `_ccby` suffix. The pack FAQ says: CC0 = "donated this asset to the public domain ... There are no restrictions on the use"; CC-BY = use as you like "as long as you give credit to the author".
- **Sketchfab:** the licence was read from each model's own record (the Sketchfab v3 API, which is the data the model page shows). Every Sketchfab pick below shows **"CC Attribution"**, linked to `creativecommons.org/licenses/by/4.0/`, and is downloadable for free (a free Sketchfab login is needed to download; we did not sign up).
- **Poly Haven:** "Our assets are all licensed as CC0, which is effectively Public Domain" (polyhaven.com/license).

MH assets come as `.mhclo` + `.obj` + material files. With MPFB2 (Library settings > install asset pack) they fit the MakeHuman base mesh and follow its shape keys and rig automatically. That makes them the strongest bases for the soft garments. Generic Sketchfab garments would need manual fitting or wrapping to Max's body and skin weights.

---

## 1. Long-sleeve button-up collared shirt (untucked, rolled to forearm; we texture blue/white stripes)

| Rank | Name | URL | Licence (verified) | Author (credit) | Poly / format | Rig / MH fit | Suitability |
|---|---|---|---|---|---|---|---|
| 1 | **male_casualsuit03** (MH system asset: striped button-up shirt worn untucked, plus jeans) | https://static.makehumancommunity.org/assets/assetpacks/makehuman_system_assets.html (zip: https://files.makehumancommunity.org/asset_packs/makehuman_system_assets/makehuman_system_assets_cc0.zip) | **CC0** (pack page lists "CC0" for every item) | MakeHuman team (CC0, credit optional) | MH proxy (low-mid poly), .mhclo/.obj | **Fits MH/MPFB natively**, follows the rig | Best fit by far. The thumbnail already shows a vertically striped, collared, buttoned shirt worn untucked over jeans. Sleeves are full length and need a roll-up edit (sculpt or shape key, plus a cuff-band mesh). Shirt and jeans are one asset: split them by material/vertex group in Blender if we want them separate. |
| 2 | **elvs_male_shirt_untucked_bd1** (male shirt, untucked, button-down) | Pack: https://static.makehumancommunity.org/assets/assetpacks/shirts02.html (zip: https://files.makehumancommunity.org/asset_packs/shirts02/shirts02_ccby.zip). Old asset page http://www.makehumancommunity.org/node/1800 is offline. | **CC-BY** (pack page) | Elvaerwyn | MH proxy, .mhclo/.obj | **Fits MH/MPFB natively** | Long sleeves, button-down collar, untucked hem, two chest patch pockets (could be deleted). Separate garment, so it pairs freely with any jeans. Sleeves need rolling. |
| 3 | **(FREE) Shirt Rolled Up Sleeves** | https://sketchfab.com/3d-models/free-shirt-rolled-up-sleeves-777bc33c1d4c42b59016af6a8cbb6a71 | **CC Attribution (CC BY 4.0)** | NIXO (nixo_design) | 46.2k tris; Blender source (tags: blender3d, noai) | Not rigged; not MH-fitted (needs wrap/fit to Max) | The only free base that already has rolled-up sleeves. Garment-sim style folds; the description says it can be "worn untucked ... with jeans". It has an "N" logo print on the chest, which our stripe texture replaces. Possibly borrow just its rolled-cuff geometry for pick 1 or 2. Unrolled sibling: https://sketchfab.com/3d-models/free-shirt-cdd67020a63d47ea886f612b8d25f39e (CC BY, 52.5k tris). |
| 4 | **Shirt (Scott Alt 2) - Character Clothes (Free)** | https://sketchfab.com/3d-models/shirt-scott-alt-2-character-clothes-free-80e8c3ff182240518f5b9dd34bc541bc | **CC Attribution (CC BY 4.0)** | CT Reed (continuumreed) | 6.4k tris, "Game-ready" | Not rigged; not MH-fitted | Game-res button-down plaid shirt "featuring rolled-up sleeves and snap fasteners". Low poly, so it suits Godot, but it would need fitting to the MH body. Plaid texture gets replaced. |

Rejected: "Cotton Black Button Shirt" (ZabianRoss) is tagged CC BY but its description says "Not for comercial use", so the terms conflict; avoid. ews_striped_shirt (MH shirts02) is a striped knit top, not a button-up.

---

## 2. Straight-leg jeans (5-pocket, back patch pockets)

| Rank | Name | URL | Licence (verified) | Author (credit) | Poly / format | Rig / MH fit | Suitability |
|---|---|---|---|---|---|---|---|
| 1 | **punkduck_male_classic_jeans** | Pack: https://static.makehumancommunity.org/assets/assetpacks/pants02.html (zip: https://files.makehumancommunity.org/asset_packs/pants02/pants02_ccby.zip). Old page node/1655 offline. | **CC-BY** (pack page) | punkduck | MH proxy, .mhclo/.obj | **Fits MH/MPFB natively** | The thumbnail shows classic 5-pocket jeans: coin pocket, rivets, contrast stitching, straight leg. Back patch pockets not confirmed from the thumbnail (front view only); check on import. |
| 2 | **elvs_jeans_straight_leg** | Same pack as above. Old page node/1802 offline. | **CC-BY** (pack page) | Elvaerwyn | MH proxy, .mhclo/.obj | **Fits MH/MPFB natively** | Named straight-leg; comes with a belt, which we can delete. The leg looks slimmer and darker in the thumbnail. Good backup. |
| 3 | **male_casualsuit03 / male_casualsuit01** (jeans part) | https://static.makehumancommunity.org/assets/assetpacks/makehuman_system_assets.html | **CC0** | MakeHuman team | MH proxy | **Fits MH/MPFB natively** | If we take shirt pick 1, its jeans (mid-blue, straight) come free in the same mesh. casualsuit01 has a belted, dark-wash pair. |
| 4 | **Blue Jeans Pants** | https://sketchfab.com/3d-models/blue-jeans-pants-6fe45842b1924f6fbf9e8bb021c034c6 | **CC Attribution (CC BY 4.0)** | Sirenko | 848 tris, baked PBR (Substance) | Not rigged; not MH | Very low poly game jeans with the detail baked into textures. Only for distant shots. Fallback if the MH options fail. |

Other Sketchfab CC BY options seen but weaker: Obridje "Jeans denim pants" (140k tris, raw dark denim, CLO-style): https://sketchfab.com/3d-models/jeans-denim-pants-8825d68eae214fa58a34742e5bfa0ab3. Jels "Fred-pants- Dof4-MH" (67.5k tris; "MH" here means MetaHuman, not MakeHuman): https://sketchfab.com/3d-models/fred-pants-dof4-mh-30e3a65385ff49019e551acc524eb9b6.

Denim material (any base): Poly Haven `denim_fabric` ... `denim_fabric_06` (CC0), https://polyhaven.com/a/denim_fabric

---

## 3. Plain white low-top lace-up sneakers (no logos)

Shoes are rigid, so a generic mesh parented to the foot bone works almost as well as an MH-fitted one. The MH options still have the advantage that they already sit on the MH foot.

| Rank | Name | URL | Licence (verified) | Author (credit) | Poly / format | Rig / MH fit | Suitability |
|---|---|---|---|---|---|---|---|
| 1 | **punkduck_tennis_shoes** | Pack: https://static.makehumancommunity.org/assets/assetpacks/shoes02.html (zip: https://files.makehumancommunity.org/asset_packs/shoes02/shoes02_ccby.zip). Old page node/748 offline. | **CC-BY** (pack page) | punkduck | MH proxy | **Fits MH/MPFB natively** | White lace-up low-top tennis shoe. The thumbnail shows a white sock as part of the asset (delete it or hide it under the jeans) and a blue text print on the side; repaint the texture plain white to remove it. |
| 2 | **Low-Top Court Sneakers in Cream and Dusty Blue** | https://sketchfab.com/3d-models/low-top-court-sneakers-in-cream-and-dusty-blue-7756c01d8f6149f7aca9705b33b15e52 | **CC Attribution (CC BY 4.0)** | Iffah Kashif (IffahKash07) | 17.2k tris | Not rigged; generic | Clean, logo-free court/cupsole silhouette with white laces. Recolour the blue overlays to white. The description credits "@rappidassets.ai", so it may be AI-generated; check the topology before use. |
| 3 | **Classic Canvas Low-Top Sneakers - PBR Prop** | https://sketchfab.com/3d-models/classic-canvas-low-top-sneakers-pbr-prop-b68b5e6c2e794ebea18a2cf382b98b1b | **CC Attribution (CC BY 4.0)** | Greavity | 433k tris (high poly), 2 UV sets, 4K textures | Not rigged; generic | Exactly the canvas low-top shape (Converse-like, no visible logo in the thumbnail), but dark grey and very heavy. Decimate or retopo it, and repaint the canvas white. |
| 4 | **shoes05** (MH system asset) | https://static.makehumancommunity.org/assets/assetpacks/makehuman_system_assets.html | **CC0** | MakeHuman team | MH proxy | **Fits MH/MPFB natively** | White/grey running shoe with socks. Wrong style (runner) but CC0 and already fitted. Last-resort base for a repaint. |

Also seen: "Canvas Sneaker" by typhoonize (CC BY, 69k tris), https://sketchfab.com/3d-models/canvas-sneaker-e7d0bf88fa5a49bd851dea34aff2d9fc (the thumbnail is too small to judge). "Converse Chuck Taylor All Stars Low Tops" by Reality_3D (CC BY, 199k tris scan, a branded product). For white leather: Poly Haven `leather_white` (CC0), https://polyhaven.com/a/leather_white

---

## 4. Natural-wood Stratocaster-style guitar (3 single coils, cream/white pickguard, rosewood board, ~990 mm)

No free, downloadable, natural/blonde-finish Strat turned up (the one natural-blonde Strat on Sketchfab, rusted-moon.com's "Neil Young" model, is **not downloadable** and has a maple neck). Every option below therefore needs its body retextured to natural wood. Use Poly Haven **`ash_veneer`** or **`white_maple_veneer`** for the body and **`rosewood_veneer1`** for the board (all CC0): https://polyhaven.com/a/ash_veneer , https://polyhaven.com/a/rosewood_veneer1. None of the listings states real-world scale, so scale to **990 mm overall length** in Blender on import.

| Rank | Name | URL | Licence (verified) | Author (credit) | Poly / format | Rig | Suitability |
|---|---|---|---|---|---|---|---|
| 1 | **electric Guitar Strat Type** | https://sketchfab.com/3d-models/electric-guitar-strat-type-9c1d9c1f32b14561afa9ccb7b8b973fe | **CC Attribution (CC BY 4.0)** | krio302 | 88.7k tris | Static prop | Right spec: 3 single coils, white pickguard, rosewood fretboard with dot inlays, vibrato arm. **No visible headstock logo** in the thumbnail. Body is red: retexture it to natural ash. Clean flat-shaded materials make the retexture easy. |
| 2 | **Fender Stratocaster** | https://sketchfab.com/3d-models/fender-stratocaster-d5dac6b9f2964601b07109c78ed9e7cd | **CC Attribution (CC BY 4.0)** | andersonfo | 15.5k tris (game-friendly) | Static prop | Best detail per polygon: SSS, cream/white guard, rosewood board, sunburst body. **The headstock texture has a Fender logo**, so paint it out. The description says "textures from textures.com", whose terms may restrict redistributing the raw textures; we replace the body texture anyway. |
| 3 | **Worn out vintage Fender Stratocaster guitar** | https://sketchfab.com/3d-models/worn-out-vintage-fender-stratocaster-guitar-91ed22c58f104313817197db7ff7962f | **CC Attribution (CC BY 4.0)** | kiksart | 31.1k tris; PBR metal/rough, Substance | Static prop | Good game-res mesh with a rosewood board. Its pickguard is black and the finish is heavy relic wear, so it needs a full retexture. Headstock logo likely (it is a Fender replica). |
| 4 | **Electric Guitar Squier by Fender** | https://sketchfab.com/3d-models/electric-guitar-squier-by-fender-9851715512a949ed91f904078b74a7f8 | **CC Attribution (CC BY 4.0)** | barking_dogo | 55.5k tris | Static prop | SSS, white guard, rosewood board, red body. The headstock has a Squier logo; the author says the model "have a few issues". Backup only. |

Not suitable: Ryan_Nein (373k tris, maple board), emcnaught (502k, maple board, black), Kyaie (1.9k, maple board, toy-like), Varin (58k, maple board), OpenGameArt "Electric guitar [Blender]" (CC0 per search snippet but bass-like; page returned 403, so unverified).

---

## Paid options (not used; listed for awareness only, NOT to be bought)

| Item | What it would give | Price (as found) | Source |
|---|---|---|---|
| Marvelous Designer (Personal) | Proper garment sim: real rolled sleeves, untucked hem drape, export to Blender/Godot | US$39/month or US$280/year prepaid (reported; check the plans page for region) | https://support.marvelousdesigner.com/hc/en-us/articles/47358269350041 |
| CLO 3D (Individual) | Same as above (pattern-based garments); 14-day trial | US$50/month or US$450/year | https://clo3d.com/en/plans/individual |
| "PBR Electric Guitar (Stratocaster)", Ferocious Industries | Low-poly (4,793 tris) game Strat, 4K PBR, 10 interchangeable skins (natural not confirmed) | US$10 (Sketchfab Store, Standard licence) | https://sketchfab.com/3d-models/pbr-electric-guitar-stratocaster-9c202ac6b5744020b3ce7501705e4eca |
| Rolled-up sleeves pack (Marvelous/CLO, Genesis 8) | Ready rolled-sleeve geometry (fake roll, thick mesh) | paid, price not checked | https://www.cgtrader.com/3d-models/character/clothing/rolled-up-sleeves-pack-marvelous-clo-genesis-8-zprj-obj-fbx |
| CGTrader/TurboSquid Strat models | Many Strats, some natural finish | ~US$7-50 typical | e.g. https://www.cgtrader.com/3d-models/sports/music/fender-stratocaster-sss |

Free-but-account-gated (not used, no sign-up made): BlenderKit free tier has "White Sneakers photoscan 8k" (Kirill Alexandrov, 19.9k faces, licence field `royalty_free`) and "ESP Superstrat Guitars" (Ilias Oshan, a rack that includes an "ESP KH Ouija Natural" guitar, `royalty_free`). Both need a BlenderKit account to download.

---

## Unverified

- **MH per-asset pages are offline**, so licences for MH assets come from the official asset-pack page only (which does list a licence per asset). Descriptions, polycounts and the presence of back pockets were judged from the pack thumbnails, not from an asset page.
- **male_casualsuit03 is one combined shirt+jeans asset**: that is inferred from the thumbnail. Confirm the separate materials/vertex groups on import.
- **BlenderKit "Royalty Free" terms**: the licence docs URL redirected to a different domain (`blendkit.com`), which we did not follow, so the RF terms are unverified. Sketchfab-hosted CC BY assets are preferred.
- **OpenGameArt "Electric guitar [Blender]"**: CC0 per the search snippet only (page returned 403).
- **Real-world scale** is not stated on any guitar or shoe listing; check it on import.
- **IffahKash07 sneakers**: possibly AI-generated (description credits rappidassets.ai). The licence itself is a verified CC BY.
- **andersonfo guitar textures** are partly from textures.com (per its description); the licence on the model is CC BY, but redistribution of those raw textures may be restricted.

### Credit lines to add when an asset is adopted (CC-BY)
- "Male shirt untucked BD" by Elvaerwyn, CC BY (MakeHuman community)
- "Male classic jeans" by punkduck, CC BY (MakeHuman community)
- "Tennis shoes" by punkduck, CC BY (MakeHuman community)
- "(FREE) Shirt Rolled Up Sleeves" by NIXO (nixo_design), CC BY 4.0, Sketchfab
- "electric Guitar Strat Type" by krio302, CC BY 4.0, Sketchfab
- "Fender Stratocaster" by andersonfo, CC BY 4.0, Sketchfab
- CC0 (credit optional): MakeHuman system assets (male_casualsuit03, shoes05); Poly Haven textures (ash_veneer, rosewood_veneer1, denim_fabric, leather_white)

# Free 3D base library draft (clothes, boots, guitar, strap)

Research date 2026-12-06, web only, nothing downloaded. Licences read from the MakeHuman pack pages and from the Sketchfab public API (api.sketchfab.com/v3/models/<uid>), which returns the licence exactly as the model page states it. Sketchfab HTML pages are JS-only, so I could not eyeball them in a browser; the API is the same data source.
NOT verified: real-world dimensions of any model (must be checked after import and scaled), actual texture quality, rig status. Poly Haven API fetch returned nothing, so Poly Haven/Quaternius/Kenney were NOT confirmed to have any of these (from memory they have no fitted male tee/jeans/boots/dreadnought).

## 0. MakeHuman / MPFB2 route (best for clothes)

- Packs index: https://static.makehumancommunity.org/assets/assetpacks.html
- Licence page: https://static.makehumancommunity.org/about/license.html : "All core assets are shared under CC0" (no attribution). MPFB code = GPL, MakeHuman code = AGPL (code only, not assets). Downloaded community packs are per-pack: "01"-numbered packs are CC0, "02/03" packs are CC-BY (credit author; CC-BY is fine for commercial games if you credit).
- Fitting: every clothes item is an MHCLO asset = mesh + vertex-to-basemesh binding (each cloth vertex is bound to basemesh verts/offsets). When the body shape changes the cloth deforms with it; in MPFB2 click "refit assets to basemesh" (or enable "auto refit" per asset) after changing the base mesh. Doc: https://static.makehumancommunity.org/mpfb/docs/assets/concept_clothes_hair_bodyparts.html . Caveat: binding is to the MakeHuman default basemesh topology, so it works only if our teen body is the (modified) MH base; for a different topology use Blender Data Transfer / shrinkwrap instead.
- MPFB2 asset library: https://extensions.blender.org/add-ons/mpfb/ (Blender 4.x extension; asset packs installed through its Asset library / downloader panel, ~47 MB per pack).
- Asset-pack pages give names/authors only; poly counts and exact looks not listed (MH clothes are typically a few thousand tris). Preview in the MPFB panel before committing.

| Need | Candidate | URL | Licence | Notes |
|---|---|---|---|---|
| T-shirt | elvs_crude_t-shirt_male (Elvaerwyn) | https://static.makehumancommunity.org/assets/assetpacks/shirts01.html | CC0 | Male tee, MHCLO fitted. Name says "crude": probably simple/low-poly; check neck is crew. TOP PICK (CC0) |
| T-shirt | toigo_basic_tucked_t-shirt (MargaretToigo) | same shirts01 | CC0 | Basic tee, tucked, possibly female-cut; check |
| T-shirt | elvs_male_logo_tshirt1 (Elvaerwyn) | https://static.makehumancommunity.org/assets/assetpacks/shirts03.html | CC-BY | Male tee with logo (logo can be blanked in texture); credit Elvaerwyn |
| T-shirt | drednicolson_short-tail_camo_tee | shirts03 | CC-BY | Camo tee, long tail; not a fit unless retextured |
| Jeans | punkduck_male_classic_jeans (punkduck) | https://static.makehumancommunity.org/assets/assetpacks/pants02.html | CC-BY | Male classic jeans; TOP PICK, credit punkduck |
| Jeans | elvs_jeans_straight_leg (Elvaerwyn) | pants02 | CC-BY | Straight-leg, matches request literally; may not be gendered male; check pockets/fit |
| Jeans | elvs_jeans_bootcut | pants02 | CC-BY | Bootcut, not straight |
| Jeans (CC0) | none found | pants01 (cortu_cargo_pants, cortu_jeans_shorts, toigo_*) | CC0 | No CC0 long jeans; cortu_cargo_pants is nearest CC0 base |
| Boots | toigo_ankle_boots_male (MargaretToigo) | https://static.makehumancommunity.org/assets/assetpacks/shoes01.html | CC0 | Male ankle boots, CC0. TOP PICK on licence; lace/lug sole detail unknown, check |
| Boots | culturalibre_male_boots | shoes01 | CC0 | Male boots; style unknown |
| Boots | mindfront_shoes_biker_boots_male | https://static.makehumancommunity.org/assets/assetpacks/shoes03.html | CC-BY | Chunky biker boots; lug-ish sole likely |
| Boots | maciekg_leather_boots | shoes03 | CC-BY | Leather boots, gender unknown |

Note: none of the MH items is confirmed to have 5 visible pockets, brown colour, lug sole; textures/normal maps are easy to repaint (MH clothes are UV-mapped). Credits file needed for CC-BY items (Elvaerwyn, punkduck, Mindfront, MaciekG).

## 1. T-shirt outside MakeHuman
Not searched deeply; MH route above is the best fit because it is already body-fitted. Sketchfab CC-BY alternatives would need manual fitting.

## 2. Jeans outside MakeHuman (Sketchfab, all CC Attribution, downloadable, per API)
| Name | URL | Faces | Note |
|---|---|---|---|
| Skinny jeans (Shushilda) | https://sketchfab.com/3d-models/none-583bc3fd25e645f887bf8040355ea5af | 4,407 | Low-poly, tagged men; skinny not straight |
| Blue Jeans Pants (Sirenko) | https://sketchfab.com/3d-models/none-6fe45842b1924f6fbf9e8bb021c034c6 | 848 | Very low poly, Substance textured |
| Male pants (Jeans) (Alexander Kurmanin) | https://sketchfab.com/3d-models/none-6bee760f49614feb95baa459f40cf11b | 70,943 | Game-ready, MetaHuman-rigged (different skeleton/body), 8K textures; heavy |
(The "none-" slug redirects to the real model page by uid.) CC0 filter on Sketchfab returned zero jeans.

## 3. Work boots (Sketchfab, CC Attribution, downloadable)
| Name | URL | Faces | Note |
|---|---|---|---|
| WorkBoot (JMDavis) | https://sketchfab.com/3d-models/workboot-c2ca7ec60bbc4c8f8bca761c34448115 | 4,388 (2,196 verts) | Photoscan-based low poly; single boot; laces baked in texture (rough). Mirror for pair |
| Danner Vicious 4.5" II (3D Sneakers) | https://sketchfab.com/3d-models/none-11a3262499ca423b9f4b3b92ba022f52 | 49,999 | Scan, real work boot w/ Vibram lug sole; brand trademark; decimate; Gore-Tex style, may be black |
| Stylised Casual Boots (Broken Thumb Studio) | https://sketchfab.com/3d-models/none-83ebfa4f45074e24b31cc13edc6e9d64 | 2,622 | Handpainted, 3 colour variants, FBX; stylised match for stylised-realistic look |
Best fit overall: MH toigo_ankle_boots_male (CC0, already fitted) with a repainted brown leather/lug-sole texture.

## 4. Acoustic dreadnought guitar (all CC Attribution, verified downloadable via API)
CC0 guitar on Sketchfab: none found (CC0+guitar search only returned a guitarfish). Smithsonian/Martin: no result. Poly Haven/BlenderKit: not confirmed. Dimensions unverified for all; scale to ~104 cm long / ~51 cm body? (body length ~51 cm, lower bout ~39 cm) on import.
| Name | URL | Licence | Faces | Note |
|---|---|---|---|---|
| Yamaha F310 Acoustic Guitar Lowpoly (Ivan_WSK) | https://sketchfab.com/3d-models/yamaha-f310-acoustic-guitar-lowpoly-f06aadc646e74388a79c1c1f8011a9de | CC BY 4.0 | 9,227 | Described "Dreadnought style", tags Dreadnought; best shape + game-ready poly count. TOP PICK |
| Acoustic Guitar (Charlie Tinley) | https://sketchfab.com/3d-models/acoustic-guitar-db3fb7771099477cabbafe2aee3a99f7 | CC BY 4.0 | 22,058 | Maya + Substance 4K textures; shape not stated as dreadnought |
| Western Acoustic Guitar (Tomas_Tew, Lag) | https://sketchfab.com/3d-models/western-acoustic-guitar-044df4afd5bf442d8b0d71d80837557b | CC BY 4.0 | 84,474 | Modelled from a real Lag western guitar (dreadnought-family); author says quick model with flaws; high poly |
| Acoustic Guitar - steel string (glowbox3d) | https://sketchfab.com/3d-models/none-a8424727a3d54df89d4716966b4ab2ba | CC BY (per API list) | 22,772 | Steel string; NoAI notice in description (forbids generative-AI dataset use; irrelevant to game use but read it) |
Also seen: AshMesh Acoustic Guitar (5,698 faces, 4K PBR) https://sketchfab.com/3d-models/none-9e3696035d93488197eea9cafc838b95 ; Ryan_Nein Acoustic Martin Guitar (46,500) https://sketchfab.com/3d-models/none-af7fe35726684be9b0bfb93759af06b5 (Martin-based, trademark care).
Avoid: TurboSquid "Acoustic Guitar Folk" ($60, editorial/paid), RenderHub "Acoustic Dreadnought Guitar 02" (paid Extended licence, https://www.renderhub.com/hq3dmod/acoustic-dreadnought-guitar-02), CGTrader Martin/Fender models (royalty-free/editorial, not CC): all PAID/non-CC, price not checked.
BlenderKit: https://www.blenderkit.com/docs/licenses/ : two licences, Royalty-Free (cannot resell asset itself; fine in a game) and CC0; free plan needs an account (free), ~half library free; Full plan $9.90/month (PAID). I did not confirm a suitable dreadnought there.

## 5. Guitar strap (optional)
Nothing suitable found as a standalone model on Sketchfab (CC-BY "guitar strap" search returned only an Ibanez electric guitar and a rigged guitarist). Recommend modelling: a flat ribbon ~5 cm wide with a cloth/soft-body sim or a curve, brown leather PBR texture from Poly Haven (CC0), two end tabs.

## Summary of top picks
- T-shirt: MH elvs_crude_t-shirt_male, CC0.
- Jeans: MH punkduck_male_classic_jeans, CC-BY (credit); alt elvs_jeans_straight_leg CC-BY.
- Boots: MH toigo_ankle_boots_male, CC0 (repaint brown/lug); alt Sketchfab WorkBoot CC-BY.
- Guitar: Yamaha F310 lowpoly (Ivan_WSK), CC-BY 4.0, 9.2k faces.
- Strap: build ourselves.

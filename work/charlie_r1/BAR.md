# Charlie R1 acceptance criteria, fixed before fitting
Primary views are neutral front, left three-quarter and right three-quarter. Score Godot renders at solved cameras against approved drawings. Copy Jade’s r15 decision table, including her explicit secondary allowances, into the review. Record the stricter playbook targets for all views alongside any secondary allowances.

Skin-band IoU ≥ .97. Inner landmark RMS ≤ 1.5% of front face height. Dark-feature and lip contour distances ≤ 1.0%. Alex LPIPS ≤ .06. Mean regional CIEDE2000 ≤ 2 skin and cheeks, ≤ 3 lips, ≤ 5 iris and brows, ≤ 8 sclera. Coverage ≥ .85. Record VGG LPIPS and whole-head IoU. Blind render identification ≤ 65%. Missing measurements never count as a pass. Face-mask colour uses the cap/skin ratio from Charlie’s handoff. Mouth metrics use the reference mouth box.
# PASS BAR, engine/checkpoints/jade_char_r15.md (12-04 19:15), same numbers for Max. Do not move.
# key -> (label, unit/help, direction, threshold for primary, overrides {view or 'secondary': threshold}, decimals)
BAR = {
    'iou':          ('Outline', 'silhouette overlap, 1 = identical', '>=', 0.97, {'head_profile_l': 0.96, 'head_profile_r': 0.96}, 3),
    'lm':           ('Landmarks', 'feature positions, % of face height', '<=', 1.5, {}, 2),
    'contour':      ('Dark lines', 'lids, iris, brows, nostrils: distance, % of face height', '<=', 1.0, {}, 2),
    'lips_contour': ('Lip line', 'lip outline distance, % of face height', '<=', 1.0, {}, 2),
    'lpips':        ('Look', 'perceptual difference (LPIPS), 0 = identical', '<=', 0.06, {'secondary': 0.10}, 3),
    'dE.skin':      ('Skin', 'mean colour difference (dE2000)', '<=', 2.0, {}, 1),
    'dE.cheeks':    ('Cheeks', 'mean colour difference (dE2000)', '<=', 2.0, {}, 1),
    'dE.lips':      ('Lips', 'mean colour difference (dE2000)', '<=', 3.0, {}, 1),
    'dE.iris':      ('Iris', 'mean colour difference (dE2000)', '<=', 5.0, {}, 1),
    'dE.brows':     ('Brows', 'mean colour difference (dE2000)', '<=', 5.0, {}, 1),
    'dE.sclera':    ('Eye white', 'mean colour difference (dE2000)', '<=', 8.0, {}, 1),
    'dE_skin_px':   ('Skin px', 'median per-pixel skin colour difference', '<=', 2.5, {}, 1),
    'cover':        ('Compared', 'share of the reference face actually compared', '>=', 0.85, {}, 2),
}

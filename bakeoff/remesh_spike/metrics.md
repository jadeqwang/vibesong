| file | faces | quad% | tris | ngons | poles(valence!=4, interior) | poles eye zones | poles mouth zone | mean dist mm | p99 mm | Hausdorff mm |
|--|--|--|--|--|--|--|--|--|--|--|
| im_dom3000.obj | 3057 | 89.5 | 214 | 108 | 307 | 101 | 17 | 0.19 | 1.84 | 3.43 |
| im_dom6000.obj | 6053 | 92.1 | 344 | 137 | 457 | 119 | 40 | 0.12 | 1.45 | 3.87 |
| im_q1500_crease.obj | 5896 | 100.0 | 0 | 0 | 384 | 94 | 33 | 0.18 | 1.98 | 5.98 |
| im_q1500_nd.obj | 5926 | 100.0 | 0 | 0 | 368 | 79 | 42 | 0.16 | 1.94 | 5.84 |
| im_q1500_nob.obj | 5627 | 100.0 | 0 | 0 | 226 | 84 | 7 | 0.27 | 3.19 | 8.63 |
| im_q1500.obj | 5992 | 100.0 | 0 | 0 | 392 | 98 | 29 | 0.15 | 1.77 | 5.67 |
| im_q1500_r2.obj | 6066 | 100.0 | 0 | 0 | 560 | 121 | 58 | 0.16 | 1.97 | 6.26 |
| im_q2500.obj | 9884 | 100.0 | 0 | 0 | 546 | 129 | 59 | 0.10 | 1.28 | 3.84 |
| im_q750.obj | 2969 | 100.0 | 0 | 0 | 230 | 74 | 12 | 0.25 | 2.56 | 7.56 |
| qf_vox_10000.obj | 9351 | 100.0 | 0 | 0 | 364 | 79 | 35 | 0.94 | 3.12 | 16.67 |
| qf_vox_3000.obj | 2955 | 100.0 | 0 | 0 | 222 | 43 | 39 | 1.18 | 6.04 | 18.33 |
| qf_vox_6000.obj | 5620 | 100.0 | 0 | 0 | 322 | 67 | 37 | 0.99 | 4.09 | 19.84 |
| qw: jade_clean_rem_p0_1_quadrangulation_smooth_fixed.obj (QuadWild, src jade_clean.obj) | 10412 | 100.0 | 0 | 0 | 268 | 19* | 2* | 0.14 | 1.16 | 7.20 |
| qw: makehuman_head_rem_p0_1_quadrangulation_smooth.obj (QuadWild, src makehuman_head.obj) | 8358 | 100.0 | 0 | 0 | 128 | 17* | 12* | 0.73 | 7.85 | 13.05 |

\* QuadWild rows (added 2026-12-03 by the remesh subagent): eye/mouth counts use LANDMARK boxes (world-space boxes round the painted
eyes/mouth, front surface only), not the bbox fractions above, because the QuadWild inputs have different bounding boxes; distances are
vs each mesh's own source. Apples-to-apples table (all rows recomputed with landmark boxes): qw/metrics_qw.md (qw/tools/metrics2.py).

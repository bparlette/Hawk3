# Magic Loop Factory — MANIFEST

Local VM builds 2026-12-23: 06a/06b/07/09 done (540x960 render, lanczos master — see each SEAM-CHECK.md). Blender 01-05b/08/10a/10b masters pending M4 overnight render.

| master | probe | bytes |
|---|---|---|
| 06_bouncing_ring_2d/06a_doubling_balls/master.mp4 | 1080,1920,60/1,360 6.000000 | 27772083 |
| 06_bouncing_ring_2d/06b_shrinking_ring/master.mp4 | 1080,1920,60/1,360 6.000000 | 3350958 |
| 07_ribbon_slice_2d/master.mp4 | 1080,1920,60/1,360 6.000000 | 1578551 |
| 09_portal_drop_2d/master.mp4 | 1080,1920,60/1,360 6.000000 | 1440537 |

## Update 2026-12-23 late (d001b06 execution)

- Masters PASS in repo: 05b, 06a, 06b, 07, 09 (5/13). 05b loop-5x excluded (481MB, regenerable from master).
- 02 inset-well fixed (full-frame Droste dissolve), R2 proof PASS at 8spp; recheck at 160spp.
- R2 proofs: 01,02,03,04,05a,05b,08. 05a absolute RMSE gate FAIL at 8spp (ratio/luma/stall pass), master-spp recheck owed.
- 08 R2 PASS proof; 10a/10b R1 smoke PASS (--theme holiday / --face-dir verified).
- Overnight M4 masters owed: 01,10a,10b,02,08,03,04,05a via render_overnight_all.sh. No YouTube upload.

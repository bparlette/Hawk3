# Magic Loop Factory — Part A proof notes (2026-12-23, base origin/main d001b06)

Work copy only (`~/workspace/proactivity/magic-factory-A-2026-12-23/`); standing clone untouched, no git push, no YouTube.
Master settings untouched everywhere (1080x1920, 160spp, OIDN in build.py/harness). Blender proofs below are
180x320 / 8spp / OIDN-on CPU renders via `proof_render.py` unless stated — labeled proof, not master.

## 1. 02_softbody_tetris_3d — inset FIXED in code, proof PASS
Root cause: Droste portal was a 1.98x3.47 tablet centred at z=1.66 (frame centre ~2.80) scaling 0.20->1.0
F0214-248 while the camera dolly (slow-start `0.25u+0.75u^1.45` over F0222-361) lagged ~110 frames, so
F0228-F0341 showed a smaller inset well floating over the real stack (stack only shifted `comp*0.55`).
Fix in `02_softbody_tetris_3d/build.py` (original kept as `build.py.orig-d001b06`, original sheets in `_orig_d001b06/`):
- `PORTAL_W = WELL_W + 0.24` => inner face 3.27x5.81, overfills visible frame (~3.09x5.49 at portal plane) from first visible frame; `z_portal = z_center`.
- Reveal is a Transparent<->Droste dissolve F0214-300 at full scale (no growing tablet); camera lock math unchanged in form (`D_LOCK` recomputes to ~10.49).
- Portal camera-only ray visibility (no shadow/diffuse/glossy/transmission) + brass rim + Droste material on ALL portal faces
  (opaque back interior showed through the transparent front as a dark slab: first proof F0228 luma 31.7, after fix 113.7).
- Stack compression `comp*0.55` -> full `comp` (1 row).
Proof (180x320/8spp): contact-sheet/seam-strip/r2_metrics regenerated, ROUND2 PASS
(RMSE pre/seam/post 2.665/16.543/10.935, luma pop 3.38, stall 0). Seam RMSE is noise-dominated at 8spp
(blur-4 RMSE 360-vs-1 = 5.4); expect lower at 160spp master. `proof-inset-gone.jpg` = F0228/280/341/360/1, well fills frame, zero inset.
Tradeoff: transition is now a full-frame dissolve to Frame 1, not a zoom into a small portal (zero-inset requirement).

## 2. 01_domino_droste_3d — smoke PASS x2 (1 frame each, 270x480/8spp, F0090)
- `--theme holiday`: PASS, crimson/emerald lacquer + gold pips (`smoke_01_holiday/_frames_r2/frame_0090.png`).
- `--face-dir meme_faces_copy` (read-only copy of standing-clone untracked meme_faces): PASS, meme face + "99.9" mapped (`smoke_01_faces/_frames_r2/frame_0090.png`).

## 3. R2 proofs 03/04/05a/05b (contact-sheet.jpg, seam-strip.jpg, r2_metrics.json generated)
- 03_rotation_flip_3d (180x320/8spp): PASS, RMSE 18.398/17.628/16.905 ratio 1.006, luma pop 0.24, stall 0.
- 04_penrose_stair_25d (180x320/8spp): PASS, RMSE 5.094/5.735/4.626 ratio 1.189, luma pop 0.04, stall 0.
- 05a_pendulum_wave (180x320/8spp): FAIL on absolute gate only — RMSE 37.997/38.818/39.279 (gate <26) but ratio 1.019,
  luma pop 0.16, stall 0: seam continuity is excellent; chrome/gold specular noise at 8spp sets the RMSE floor. Re-check at master spp.
  Visual note: filaments render as white ribbon shards above the spheres in proof frames.
- 05b_chladni_sand (540x960, native build.py r2): PASS, RMSE 7.763/10.586/7.752 ratio 1.363, luma pop 0.69, stall 0.

## 4. 05b master — DONE, PASS
`master.mp4` 1080x1920, 360f, 6.000s, 60fps (ffprobe count_frames), crf16 slow yuv420p faststart, aac 256k,
volumedetect max -1.7dB / mean -21.7dB; `preview540.mp4`, `thumbnail.png` (F0252), `loop-5x.mp4`, `SEAM-CHECK.md` PASS
(seam RMSE 4.164, ratio 1.838, luma pop 0.19, stall 0; metrics from decoded master at 270x480).
Encode was streamed rawvideo via `stream_05b_master.py` (identical frame sequence/encode settings) because
360 grain PNG intermediates (~1.14GB, 3.17MB/frame) exceeded VM disk quota; partial `_frames_r3` PNGs deleted.
Sizes: master 101MB, loop-5x 504MB (stream copy of grain master).

## Gaps / not done
- No 160spp master renders for 01-05a (CPU VM, no GPU); R2 proofs are low-res/low-spp as labeled. 05a gate + 02 seam RMSE need master-spp recheck.
- 05b contact/seam sheets are 540x960 R2 versions, not regenerated from 1080 master frames.

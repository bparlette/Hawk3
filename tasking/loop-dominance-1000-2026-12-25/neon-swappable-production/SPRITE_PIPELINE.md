# `SPRITE_PIPELINE.md` — 100-Sprite Generation Pipeline for Any Chosen Character (< 1 Session)

> **Cast Lock Status:** Final characters are **NOT locked yet**. Every engine and character pack in `neon-swappable-production/` treats characters as swappable plugins. When Cherie selects the winning cast, follow this exact 3-stage pipeline to ship a 100% on-model 100-sprite pack in **under 25 minutes** without touching any physics or loop engine.

---

## Why Hybrid AI-Turnaround + Locked Vector Rig Beats Raw 100-Prompt AI Generation

During proof testing on **Gloop** (`neon_creatures`) and **Hero Bot Placeholder** (`moth_mechanics`), we generated 2×2 Nano Banana AI turnaround sheets (`ai-concept-sheet.png`) and audited pose-to-pose drift honestly:

1. **Observed AI Drift Caught in Audit:**
   - On `gloop/ai-concept-sheet.png`, poses 1, 3, and 4 use dark kawaii iris-pupil eyes with white specular sparkles, while pose 2 drifted to white-sclera pinpoint eyes.
   - On `sprout_bot_ph/ai-concept-sheet.png`, pose 1 uses rounded claw-mittens while pose 2 grew 4-finger cartoon hands.
   - Direct 100-image diffusion generation drifts eye spacing, outline thickness (`#1A1822`), anchor center (`[0.5, 0.5]`), and color hexes across 100 frames — causing visible pop/jitter at 60fps.
2. **Our Production Fix (Zero Off-Model Sprites Shipped):**
   - **Stage 1 (AI Concept Seed — 3 min):** Generate one 2×2 AI turnaround sheet on pure `#FFFFFF` white to lock silhouette charm, specular placement, proportions, and color harmony.
   - **Stage 2 (Rig Spec Extraction — 8 min):** Encode the exact silhouette curves, hex palette, outline ratio (`9.5%` of radius), and accessory geometry in `pack.json` + `shared_rig.py` / `shared_rig.js`.
   - **Stage 3 (Deterministic 100-Sprite Bake — ~1.5 sec CPU):** Run `./press sprites --pack <pack_id> --character <char_id> --sheet` to bake all **100 transparent `512×512` RGBA PNGs**, verify **0-pixel border clipping**, verify **24px / 44px / 64px / 128px / 512px readability**, and pack the `10×10` (`2560×2560`) `sprite-sheet.png` + `sprites.json`.

---

## Exact Nano Banana / Image-Generator Prompt Template (Stage 1)

Use this exact prompt structure when exploring or locking a new character concept:

```text
Generate a clean 2D vector cartoon character reference turnaround sheet for an original cute character named "<NAME>" (<1-SENTENCE SILHOUETTE + PRIMARY HEX + ACCENT FEATURE>, two huge expressive eyes with white specular sparkles, rosy coral cheeks, bold dark #1A1822 comic ink outline, flat cel shading, NO text, NO labels, NO letters, NO numbers, NO watermarks, clean solid pure white background). Show 4 consistent poses in a 2x2 grid: happy front idle, shocked wide-eyed squash, determined jumping stretch, and victory star-eyes pose.
```

### Mandatory Pre-Ship Audit Checklist on AI Concept Output
- [ ] Zero burned text, letters, numbers, signatures, or watermarks.
- [ ] Zero copied third-party IP.
- [ ] Silhouette reads cleanly when downscaled to `44×44` and `24×24`.
- [ ] Any pose-to-pose drift (eye style, limb count, line weight) noted and normalized in Stage 2 before baking the 100 sprites.

---

## Exact 100-Sprite Manifest (`5 × 20 = 100` Canonical Frames)

Every character baked via `./press sprites --pack <pack> --character <char> --sheet` outputs:

| Frames | Category | Exact 20 Frame IDs |
|---|---|---|
| `00–19` | **20 Expressions** | `expr_happy`, `expr_shocked`, `expr_scared`, `expr_dizzy`, `expr_sleepy`, `expr_determined`, `expr_proud`, `expr_sad`, `expr_laughing`, `expr_impact`, `expr_blink`, `expr_side_eye`, `expr_heart_eyes`, `expr_star_eyes`, `expr_spiral_eyes`, `expr_mouth_o`, `expr_grin`, `expr_worried`, `expr_relieved`, `expr_victory` |
| `20–39` | **20 Squash/Stretch** | `pose_idle`, `pose_squash_soft`, `pose_squash_hard`, `pose_stretch_fall`, `pose_stretch_jump`, `pose_lean_l`, `pose_lean_r`, `pose_spin`, `pose_tumble`, `pose_flattened`, `pose_inflated`, `pose_wobble_l`, `pose_wobble_r`, `pose_bounce_apex`, `pose_landing`, `pose_rolling`, `pose_sliding`, `pose_stuck`, `pose_escaping`, `pose_reset` |
| `40–59` | **20 Rotations/Views** | `view_front`, `view_three_quarter_l`, `view_three_quarter_r`, `view_side_l`, `view_side_r`, `view_back`, `view_top`, `view_bottom`, `view_upside_down`, `view_tilt_15`, `view_tilt_30`, `view_tilt_45`, `view_tilt_90`, `view_roll_01` .. `view_roll_07` |
| `60–79` | **20 Variants** | `var_hero`, `var_wrong_color_anomaly`, `var_gold`, `var_rainbow`, `var_night`, `var_ice`, `var_fire`, `var_candy`, `var_metal`, `var_ghost`, `var_shadow`, `var_outline`, `var_silhouette`, `var_glow`, `var_matte`, `var_glossy`, `var_sticker`, `var_plush`, `var_crystal`, `var_cardboard` |
| `80–99` | **20 Props** | `prop_sprout`, `prop_watering_can`, `prop_magnet`, `prop_spring`, `prop_balloon`, `prop_key`, `prop_door`, `prop_ring`, `prop_cup`, `prop_book`, `prop_egg`, `prop_brick`, `prop_tooth`, `prop_dice`, `prop_star`, `prop_heart`, `prop_bubble`, `prop_leaf`, `prop_gear`, `prop_portal` |

---

## Exact Commands to Add & Bake a New Character Pack in < 10 Minutes

```bash
cd tasking/loop-dominance-1000-2026-12-25/neon-swappable-production

# 1. Copy an existing pack folder as template
cp -R character-packs/neon_creatures character-packs/cherie_final_cast

# 2. Edit character-packs/cherie_final_cast/pack.json (id, colors, roles, abilities)

# 3. Bake all 100 512x512 transparent PNGs + 2560x2560 sprite-sheet.png + sprites.json
./press sprites --pack cherie_final_cast --character <hero_id> --sheet

# 4. Validate pack contract & 24px/44px/64px/128px/512px readability strip
./press verify --packs cherie_final_cast

# 5. Re-render TOP_30 with the new cast (zero engine changes!)
./press batch --queue TOP_30 --limit 30 --character-pack cherie_final_cast
```

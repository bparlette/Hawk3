# `sprout_bot_ph` (Hero Bot Placeholder) — 100-Sprite Sheet & Atlas

- **Pack:** `moth_mechanics` (`final_cast_locked: false`)
- **Total Transparent Sprites:** `100` (`20` expressions + `20` squash/stretch poses + `20` rotations/views + `20` color/material variants + `20` props)
- **Individual PNGs:** `individual/*.png` (`512x512` transparent RGBA, 0px border clipping verified)
- **Atlas Sheet:** `sprite-sheet.png` (`10x10` grid = `2560x2560` transparent RGBA, `256x256` per cell)
- **Frame Map:** `sprites.json` (`anchor = [0.5, 0.5]`)
- **AI Concept Turnaround Seed:** `ai-concept-sheet.png` (generated via Nano Banana 2x2 turnaround; minor pose-to-pose AI drift — e.g. sclera vs pupil-iris eyes on pose 2 / finger count — was audited and normalized into the 100% locked parametric vector rig before baking the 100 frames so zero off-model sprites ship).

## Regenerate Command
```bash
./press sprites --pack moth_mechanics --character sprout_bot_ph --sheet
```

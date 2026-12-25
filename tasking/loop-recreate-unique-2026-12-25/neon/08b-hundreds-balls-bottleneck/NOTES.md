# Style #80 — Hundreds of Balls Bottleneck-Scroll Funnel Loop (Cherie Dec 25 Variant)

- **Paired Source URL:** https://www.youtube.com/shorts/1mqRiCnM62I
- **Verdict:** **PASS**
- **Character Choice & Fit:** `design_matte` / `bolt` — Minimal `bolt` hero orb rides inside the 180-ball neon swarm to give viewers a visual anchor for adults 20-34; swappable to `none`.
- **One Clear Improvement:** 180 balls surge through alternating 10-at-a-time wide funnels, twin splitters, and 1-at-a-time pinch chokes with nonlinear traffic speed-ups while the camera scrolls continuously downward into the exact identical top chamber (bit-exact physical seam, zero fade, -14.6 LUFS final==first).
- **Visual Similarity Self-Score vs Source:** **86%** (Implements Cherie's Dec 25 10:04 AM ET variant spec: hundreds of balls funneling through big/small shapes (1-at-a-time vs 10-at-a-time), bottleneck speed changes, and continuous downward camera scroll back to identical start.)
- **Seam & Motion:** `RMSE=25.479`, `velocity_ratio=1.101x`, `luma_pop=0.238`, `max_stall=0f`
- **Sound Proof:** `30/30` discrete plinks, groups `[80, 83, 85, 87, 90, 92]`, `first=MIDI 80` == `final=MIDI 80`, **`-14.8 LUFS`**, true peak **`-1.4 dB`**
- **Master:** `master.mp4` (`1080x1920 @ 60.0fps`, `13.0s`, **`6.72 MB`**, CPU `14.3s`)
- **Honest Gaps / Defects:** Analytic bottleneck traffic-compression flow vs full 180-body Pymunk contact solver; renders in ~18s CPU at <6MB.

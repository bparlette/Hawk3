# Magic Loop Factory (`01_domino_droste`) — How It Works & How to Run on Mac, Linux VM, or Google Colab

## 1. Architecture (Why It Uses ~80% Fewer Tokens)

Instead of writing 500+ lines of WebGL/Three.js boilerplate per loop, all loops share 3 tiny deterministic modules:

1. **`loop_harness.py`** — Shared Blender 5.x Cycles studio harness:
   - Auto-selects the fastest GPU backend: **`METAL`** (Apple Silicon Mac) → **`OPTIX`** / **`CUDA`** (Google Colab T4/L4/A100 or Linux NVIDIA) → **`CPU`** fallback (headless Linux VM).
   - Enables **OpenImageDenoise** (`RGB_ALBEDO_NORMAL`), adaptive sampling (`0.02`), `AgX` color management, `65mm` portrait lens (`sensor_fit='VERTICAL'`, `f/2.8` DoF), luxury 3-point studio lighting (warm golden key + cool steel rim + overhead highlight strip), and procedural PBR materials (beveled pearl-ivory, subtle glossy obsidian marble, brushed brass, and the 2-Pass Linear EXR Droste shader).
2. **`synth_audio.py`** — Shared `48 kHz` stereo circular Shepard-tone synthesizer (`6.000s` = `288,000` samples exact):
   - 9 midrange ivory/slam/tick hits (`800Hz–3.6kHz`), 3-octave Shepard spectral envelope centered at `1250Hz` (pitch rises endlessly across loops), 3-tap room reverb folded circularly onto `0.0s`, `-52 dBFS` room bed with `20ms` equal-power seam crossfade, peak normalized to `-1.5 dBFS`.
3. **`seam_check.py`** — Automated 3-Round visual + numeric gate and FFmpeg packager:
   - **Round 1 (`--mode r1`):** Stitches ONLY 3 low-sample stills (`F0001 | F_beat | F0360`) into `r1_check.jpg` (1 single vision call, ~9s on M4!). Fix lookdev/framing/clipping before rendering motion.
   - **Round 2 (`--mode r2`):** Renders only ~36 frames (`540×960 @ 16 spp`, ~55s on M4) for a 20-frame `contact-sheet.jpg` + 20-frame `seam-strip.jpg` (`F0351..F0360` + `F0001..F0010`) and gates `RMSE(360, 1) > 0.25`, velocity continuity, brightness pop, and zero stalls (`<= 2` frames).
   - **Round 3 (`--mode r3`):** Only runs after R1 + R2 PASS. Renders full `1080×1920 @ 32 spp` (`F0001..F0360`), encodes `master.mp4` (`H.264 yuv420p +faststart`), `preview540.mp4`, `loop-5x.mp4`, `thumbnail.png` (at `F_beat`, zero text), and `SEAM-CHECK.md`.

## 2. How `01_domino_droste` Locks Pixel-Perfectly

- **2-Pass Linear EXR Droste:** Pass 1 renders `F0001` as a 16-bit Linear EXR (`pass1_frame0001.exr`). Pass 2 UV-maps it onto the flat back face of Domino #8 (`W=1.08, H=1.92, T=0.24`), crossfading glossy PBR → pure Linear Emission (`1.0`) over `F0330–F0360` for exact AgX match.
- **Exact inner-bevel 9:16 math:** Beveling `1.08×1.92` equally by `0.022` narrows the flat inner face slightly; we lock `W_IN = 1.036`, `H_IN = W_IN * (16/9) = 1.8418`, and `D_LOCK = H_IN * (65/36)` so BOTH edges lock `100.0%` at virtual Frame `361` (`F0361`) with zero white bevel sliver.
- **Zero clipping / occlusion:** Domino #7 kisses #8 cleanly at `33°` during the 27-frame (`F0152–F0179`) hesitation, then #8 glides forward `0.92` units along the slick obsidian marble as it slams flat (`F0220`), leaving its back face 100% unobstructed for the `-90°` roll + `-Z` camera dive.
- **Round 2 Measured Result (M4 Metal):** `PASS` — `RMSE(360,1) = 10.089`, `Luma pop = 1.52`, `Max stall = 0`, `Audio peak = -1.5 dBFS`.

---

## 3. Running on Google Colab (Fastest for Full 360-Frame Masters!)

An NVIDIA **L4** or **A100** (or even free **T4**) on Google Colab runs Cycles `OPTIX`/`CUDA` ~3–8× faster than M4 (~1–2s/frame at `1080×1920 @ 32 spp` → **~6–10 min** for a full 360-frame master vs ~44 min on base M4!).

Paste into a Colab GPU notebook (`Runtime -> Change runtime type -> T4 / L4 / A100 GPU`):

```bash
# 1. Install Blender 4.2+ / 5.x headless on Linux + Python deps
!wget -q https://download.blender.org/release/Blender4.2/blender-4.2.3-linux-x64.tar.xz
!tar -xf blender-4.2.3-linux-x64.tar.xz && mv blender-4.2.3-linux-x64 /opt/blender
!pip -q install pillow numpy

# 2. Clone repo (use PAT or upload tasking/magic-loop-factory-2026-12-23/)
# cd /content/Hawk3/tasking/magic-loop-factory-2026-12-23

# 3. Synthesize circular Shepard audio + run R1 -> R2 -> R3
!python3 synth_audio.py --loop 01_domino_droste --out 01_domino_droste/audio.wav
!/opt/blender/blender -b --factory-startup --python 01_domino_droste/build.py -- --round r1 --samples 16
!python3 seam_check.py --mode r1 --frames 01_domino_droste/frames_r1 --loop-dir 01_domino_droste --beat 165

!/opt/blender/blender -b --factory-startup --python 01_domino_droste/build.py -- --round r2 --samples 16
!python3 seam_check.py --mode r2 --frames 01_domino_droste/frames_r2 --loop-dir 01_domino_droste --beat 165 --audio 01_domino_droste/audio.wav

!/opt/blender/blender -b --factory-startup --python 01_domino_droste/build.py -- --round r3 --samples 32
!python3 seam_check.py --mode r3 --frames 01_domino_droste/frames_r3 --loop-dir 01_domino_droste --beat 165 --audio 01_domino_droste/audio.wav
```

## 4. Running on Apple Silicon Mac (M4) or Moth's Linux VM

```bash
cd tasking/magic-loop-factory-2026-12-23
python3 synth_audio.py --loop 01_domino_droste --out 01_domino_droste/audio.wav
blender -b --factory-startup --python 01_domino_droste/build.py -- --round r1 --samples 16
python3 seam_check.py --mode r1 --frames 01_domino_droste/frames_r1 --loop-dir 01_domino_droste --beat 165
```

- **Tip for CPU-only Linux VM:** R1 (3 stills) & R2 (~36 stills) run fine on CPU for fast lookdev/seam checks, while R3 (`360 × 1080×1920 @ 32 spp`) should run on **M4 Metal** or **Colab GPU** (CPU-only VM would take hours).
- **Speed tip on M4:** Dropping `--samples 24` with OpenImageDenoise cuts M4 R3 render time by ~25% with nearly identical denoised quality.

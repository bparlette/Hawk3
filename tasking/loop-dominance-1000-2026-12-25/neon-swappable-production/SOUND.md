# `SOUND.md` — Measured Proven-Channel Acoustic Profiles & Synthesis Recipes (2026-12-25)

> **Policy & Originality Lock:** Zero source audio files were saved or copied. All reference telemetry below was measured in RAM via `yt-dlp -f ba -o - | ffmpeg -af volumedetect,ebur128` + 24 kHz FFT/onset analysis (`engine/measure_proven_channels.py`, saved in `proven_channels_benchmark.json`). Note: `tasking/loop-proven-match-2026-12-25/` was not present on `origin/main` at pull time, so we measured the live top videos directly.

---

## 1. Live Measured Acoustic Telemetry (Top Recent Shorts, Measured 2026-12-25)

| Proven Channel | Verified Handle | Sampled Top Video | Duration | Integrated Loudness | Max Peak (`volumedetect`) | Mean Level | Hit Density | Spectral Centroid | Acoustic Signature |
|---|---|---|---:|---:|---:|---:|---:|---:|---|
| **BallVerse** | `@BallVerse22` | `rn_YZ8fxK84` (*Verity Pikachu Arena*, `486,777` views) | `14.0s` | **`-14.4 LUFS`** | **`-2.3 dBFS`** | `-21.7 dB` | `1.89 hits/s` | **`2,062.6 Hz`** | Bright glossy synth-marimba / kalimba bounce notes + crisp barrier break pop; zero voice. |
| **GridLoops** | `@GridLoops` | `oFgt6kAJqAo` (*Long Wooden Tables Spin...*, `6,007,012` views) | `6.0s` | **`-24.7 LUFS`** | **`-12.9 dBFS`** | `-28.9 dB` | `3.31 hits/s` | **`1,514.1 Hz`** | Soft, warm wooden hop-click per table/cube lock (`~1.5 kHz` resonant woodblock), gentle room tail, zero voice. |
| **Oddlume** | `@oddlumelab` | `mx_89Vcytag` (*The Tiny Plus Sign Holds...*, `33,619,146` views) | `9.0s` | **`-14.1 LUFS`** | **`-2.0 dBFS`** | `-19.1 dB` | `7.95 hits/s` | **`2,046.6 Hz`** | Rapid-fire tactile LEGO/acrylic brick snap-clicks (`~8/s`, `~2.05 kHz`) climbing toward the center hole, zero voice. |
| **Zack D. Films** *(adapted to wordless Foley)* | `@zackdfilms` | `l6wc3_g3phc` / `f4maj812xzQ` (*Fake Bounce Trick*, `6,976,082` views) | `26–30s` | `-10.0 LUFS` *(narrated)* | `0.0 dBFS` | `-13.2 dB` | `5.96 hits/s` | `1,283.3 Hz` | Heavy low-mid mechanical impacts (`90–240 Hz` thump + `1.3 kHz` crunch/splash). For `@LoopSoupAI` we **strip all voice** and synthesize pure mechanical/water Foley at `-15.5 LUFS` / `-2.0 dBFS` peak. |

### Key Loudness & Improvement Finding
- `@BallVerse22` (`-14.4 LUFS`, `-2.3 dBFS` peak) and `@oddlumelab`'s `33.6M` outlier (`-14.1 LUFS`, `-2.0 dBFS` peak) sit right on YouTube Shorts' `-14 LUFS` target without clipping, whereas `@GridLoops` (`-24.7 LUFS`, `-12.9 dBFS` peak) is ~10 dB quieter on mobile speakers.
- **Our Synthesis Target:** Peak locked to **`-2.0 dBFS`** (passing the `<= -1.0 dBFS` hard QA gate while matching `@oddlumelab` `-2.0 dB` and `@BallVerse22` `-2.3 dB`), mean `-19 to -24 dB`, **zero voice**, circular modulo reverb buffer (`idx % n_samples`) for zero seam click.

---

## 2. Mathematical Pitch Closure: How "Pitch Rises With Progress" AND "Final Note Equals First"

Every loop uses a **4-Octave Raised-Cosine Shepard Tone Stack** (`engine/audio_synth.py`):
- For normalized progress `p_k = k / N` (`k = 0, 1, ..., N-1` events across the loop):
  $$f_m(p_k) = f_{\text{base}} \cdot 2^{m + (p_k \bmod 1)}, \quad m \in \{0, 1, 2, 3\}$$
  weighted by a raised-cosine bell envelope centered on each format's measured spectral centroid (`1,514 Hz` for wood/grid hops, `2,050 Hz` for Oddlume/BallVerse clicks & bounces, `1,280 Hz` for mechanical/water physics):
  $$W(f) = \frac{1}{2}\left(1 + \cos\left(\pi \cdot \text{clamp}\left(\frac{\log_2(f / f_{\text{center}})}{2}, -1, 1\right)\right)\right)$$
- **Why this closes the loop mathematically:** Every step $k \to k+1$ shifts all partials upward in pitch, creating non-stop rising suspense, while at virtual step $k = N$ ($p_N = 1.0 \equiv 0.0 \pmod 1$), the partial set $\{f_0, f_1, f_2, f_3\}$ and weights $\{W_0, W_1, W_2, W_3\}$ are **bit-for-bit identical to step $k = 0$ (the very first note)**!

---

## 3. Exact Synth Recipe Per Proven-Match Format (`engine/audio_synth.py`)

| Archetype | Replicated Channel | Recipe ID | Centroid Target | Event Timbre | Payoff Sound (`82–88%` Beat) | Seam Note Closure |
|---|---|---|---:|---|---|---|
| `grid_anomaly` | `@GridLoops` + `@oddlumelab` | `grid_wood_click` | `1,520 Hz` (v1) / `2,040 Hz` (v2) | Soft hollow wood-hop + crisp tile snap + cute character squeak on slam | Warm harmonic octave chord swell as last hole opens | Last zoom whoosh resolves onto `p = 0.0` root click |
| `arena_escape` | `@BallVerse22` | `ballverse_kalimba` | `2,060 Hz` | Glossy marimba/kalimba bounce note per wall hit (`~2–4/s`) | Shimmering shell-break pop + harmonic triad | Final escape bounce lands on `p = (N-1)/N -> 0.0` |
| `ski_slope_balls` | `@BallVerse22` | `alpine_glide_pop` | `1,950 Hz` | Soft ramp landing boings + crisp gate-chime ticks | Air-launch shimmer + basin catch chime | Chute drain note wraps to top gate chime `p = 0.0` |
| `push_bigger_off` | `@BallVerse22` / Physics | `escalating_knock` | `1,420 Hz` | Escalating pitched knock (`light -> med -> heavy -> sub-thump`) | Deep `75 Hz` boss topple thud + triumphant bell | Cliff plunge swoosh locks to Frame-1 push impact |
| `washing_machine_brick` | `@zackdfilms` *(wordless)* | `washer_brick_slam` | `1,290 Hz` | Accelerating eccentric metallic drum thump-clank (`3 -> 9 hits/s`) | Pressurized door-latch pop + glass ping | Porthole dive hum wraps seamlessly to Frame-1 RPM |
| `splash_water_heights` | `@zackdfilms` *(wordless)* | `water_plunge_bell` | `1,380 Hz` | Droplet plop -> mid splash -> deep hydro-plunge bubble | Sparkling `✓` target chime + fizzy crown spray | Bubble-core rise resolves onto `p = 0.0` plop |
| `internal_death_gears` | `@zackdfilms` / `@BallVerse22` | `gear_tooth_ricochet` | `1,820 Hz` | Crisp metallic tooth-tick + rubbery character bounce squeak | Pinch-gap squeeze zip + harmonic release | Hub portal note equals Frame-1 tooth entry |
| `gear_rain` | `@BallVerse22` | `asmr_gear_rain` | `2,050 Hz` | Dense `6–9/s` crystalline kalimba/raindrop paddle chimes | Synchronized chord cascade into collector throat | Continuous Shepard rain stream (`p = 1.0 == 0.0`) |
| `merge_split` | `@BallVerse22` / Slime ASMR | `slime_merge_pop` | `1,680 Hz` | Wet bubble-bloop per pairwise fusion (`8->4->2->1`) | Deep elastic swell + crisp mitotic pop burst | Split burst lands directly on Frame-1 orbit note |

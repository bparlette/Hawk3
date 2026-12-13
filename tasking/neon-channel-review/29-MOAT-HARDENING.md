# 29 · MOAT, RIGHTS & ANONYMITY HARDENING (LIVE AUDIT + MIGRATION SPEC)

> **Audit Method:** Every file path, line number, HTTP status, git author string, and FFprobe container tag below was measured directly on live disk/endpoints on `2026-12-13`. Remember: **this document stays anonymous-first** while explicitly diagnosing where public surfaces currently leak personal identity so Cherie & Brad can close every hole cleanly.

---

## 1. Rights & Fair-Use System (Zero False Shields)

### What `<= 5s` Actually Does — and What It Does NOT Do
- **What `<= 5s` helps with:** Short isolated visual quotes (`3–5s`) combined with transformative narration, BLS data cards (`diagram_card.py`), and multi-source cuts reduce casual automated matching on long programs and strengthen a U.S. **Fair Use (`17 U.S.C. § 107`)** posture (Factor 1 transformativeness + Factor 3 amount used).
- **What `<= 5s` does NOT do (Honest Risk Reality):**
  - There is **NO legal `5-second fair use safe harbor`**. Rights holders own frame-1 exclusive rights; Content ID audio/video fingerprinting frequently triggers on **`3–5s` raw sports/music clips**, and broadcast networks can issue a manual DMCA takedown (`strike`) regardless of length.
  - **17 U.S.C. § 512(g) Anonymity Trap (CRITICAL FOR SOLE PROPRIETORSHIP):** Under U.S. DMCA statutory rules, filing a formal **Counter-Notification** to reinstate a wrongly struck video **legally requires the uploader's real legal name, physical street address, and explicit consent to federal district court jurisdiction** — transmitted directly to the claimant! An anonymous individual operator **cannot safely fight an aggressive copyright strike via § 512(g)** without either retained DMCA counsel/agent or an entity structure (`LLC + CMRA`), meaning prevention beats legal battle 100-to-1.

### Mandatory Source Risk Ladder & Per-Clip Manifest Standard
Every episode JSON manifest (`engine-v2/proof/pilot_manifests/*.json` schema) logs per cut: `{url, http_verified, in_s, out_s, duration_s, license_tier, rights_risk, fallback_if_claimed}`.

| Tier | Source Class | Monetization & Strike Risk | Channel Priority |
|---|---|---|---|
| **Tier 1 (Zero Risk)** | **U.S. Gov Public Domain (`NASA` / Wikimedia Commons PD stills + `diagram_card.py` BLS/Federal Register charts)** | **Near `0%` claim/strike exposure** | **Golden Hour Default (`100%` PD stills pilot)**; `diagram_card` charts on AiD/GC. |
| **Tier 2 (Very Low)** | Explicit CC-BY / CC0 Wikimedia Commons media with attribution in description/manifest | Very low if attribution logged | GH/GC/AiD B-roll & historical stills. |
| **Tier 3 (Moderate)** | Transformative `<= 5.0s` local TV archive / news studio / editorial press clip (`-BoqIi9oF44`, `aZ7QuTD8x9U`), **`0%` copyrighted song audio** | Content ID claim possible (`revenue redirect`, not usually strike); muting/swapping beats is fast | AiDiaries & Group Chat visual hooks paired with data cards/narration. |
| **Tier 4 (High — Cap & Isolate)** | Major League sports broadcast (`NBA/NFL/UFC` game action) or commercial pop-music clips | High Content ID match rate & league takedown vigilance | **Strict `<= 4.5s` visual-only (`nat_sound` crowd check, never studio commentary songs), ZERO background pop music anywhere.** |

### Claim vs Strike Response Playbook
1. **Content ID Claim (`no channel penalty`):** Never immediately appeal (`dispute` only on clear PD/Tier-1 errors). Either leave claim active pre-YPP, trim/replace the flagged `4s` shot cleanly in Studio editor, or re-cut future breakouts with Tier-1 diagrams.
2. **Copyright Strike (`3-strike termination hazard`):** **Do NOT blind-file a DMCA Counter-Notice under Sole Prop personal address.** Wait out `90` days for single-strike expiry if marginal, OR route any legitimate fair-use counter ONLY through IP counsel after `LLC + CMRA` exists — never expose residential address to a claimant.

---

## 2. Live Anonymity Audit (`2026-12-13` Measured Leaks & Ranked Fix List)

| Priority | Surface & Measured Evidence (`2026-12-13`) `[measured]` | Exact Leakage / Exposure Risk | Exact Fix Required |
|---|---|---|---|
| **P0 — CRITICAL** | **`https://bparlette.github.io/Hawk3/links/`** (`HTTP/2 200`, `server: GitHub.com`) & **`https://bparlette.github.io/Hawk3/aidiaries-stats/dashboard/`** (`HTTP/2 200`) | Public GitHub Pages URL contains **`bparlette`** family surname in plaintext; indexed publicly if linked in channel bios or affiliate forms. | **Never submit `github.io` URL to any bio/affiliate/sponsor.** Deploy Cherie's chosen **free Cloudflare Pages (`<neutral-brand>.pages.dev`, `$0`)** (`links/` build) + de-publish `Hawk3` GitHub Pages (`Settings -> Pages -> Unpublish`). |
| **P0 — CRITICAL** | **Public GitHub Repos + Commit Author Metadata (`git log -n 6` `[measured]`):** commits show personal local handle + email `<braidpairlette@gmail.com>` and `moth@bparlette` publicly | Anyone viewing commit history on public `bparlette/Hawk3` or `bparlette/videopress` sees real gmail, local usernames, and project notes (`"Neon"`, `"Brad"`, `"Moth"`). | Set repo visibility **Private** once Cloudflare Pages deploys link hub cleanly, AND set `git config user.name` / `user.email` to GitHub `<id>+<handle>@users.noreply.github.com` going forward. *(Note: git rewrite `filter-repo` only needed if keeping repo public; making repos Private stops external indexing immediately.)* |
| **P1 — HIGH** | **`Hawk3/aidiaries-stats/dashboard/stats.json` lines `33, 45, 113, 115, 153, 162, 264` `[measured]`** | Publicly served JSON explicitly names internal operators: `"Brad flagged"`, `"Neon fix assigned to Brad"`, `"Brad owner insights"`, `"Brad DONE"`, `"delete owed Brad-side"`. | Strip internal operator names (`Brad`, `Moth`, `Neon`) from `stats.json` public notes OR move dashboard behind Cloudflare Access (zero-cost Access protection below!). |
| **P1 — HIGH** | **`Hawk3/links/index.html` line `57` `[measured]`:** `"<p>Products we actually use, coming soon.</p>"` | FTC deceptive-endorsement risk (`16 CFR Part 255`) for curated picks on an anonymous AI-narrated hub. | Rewrite line 57 to: `"Editorial picks we research and reference on-screen. Affiliate disclosures apply when active."` |
| **P2 — MEDIUM** | **Media Container Metadata (`ffprobe` on `p2_sub.mp4` `[measured]`):** `TAG:handler_name=ISO Media file produced by Google Inc.`, `TAG:encoder=Lavf62.3.100`, `TAG:encoder=Lavc62.11.100 libx264` | Raw clips carry original downloader/OS/creation metadata if copied verbatim; Pillow/Exif PNG thumbnails can preserve macOS/tool tags unless stripped. | Enforce `-map_metadata -1 -fflags +bitexact` on EVERY master/variant in `build_episode_v2.py` & `surface_variants.py`; re-encode PNGs via Pillow `save()` without Exif/tEXt chunks. |

### Complete `$0` Cloudflare Pages + Dashboard End-State (Without `github.io`)
1. **Public Link Hub (`<neutral-hub>.pages.dev`, `$0`):** Connected to a **Private** deployment repo or `wrangler pages deploy ./links --project-name <brand-hub>` directly from Moth's host (`zero` GitHub Pages). Contains only anonymous brand copy (`VIRAL MOMENTS - FUNNY NEWS - EVERY DAY`), clean bio links, UTMs, and verified handles.
2. **Internal Stats Dashboard Without `bparlette.github.io` (`$0`):**
   - Host `aidiaries-stats/dashboard/` on a **separate** Cloudflare Pages project (`<internal-stats>.pages.dev`) protected by **Cloudflare Zero Trust Access Free Tier (`<= 50` users `$0`)** gated strictly to Cherie's + Moth's + Brad's email OTPs!
   - Moth's existing `aidiaries-stats` push script triggers `wrangler pages deploy` (or private repo webhook) cleanly -> Cherie & Brad view live `stats.json` on mobile behind login, while **0%** of internal `Brad`/`Moth`/`stats.json` operational logs are visible to the open web or search engines!

---

## 3. Copycat Defense, Trademark Timing & 3-2-1 Catalog Backup

- **What Stops a Bigger Channel Cloning Us Tomorrow:** Not any single graphic trick (visual templates are always copyable). Our real copycat moat is **(1) Speed + `T-6h`/breakout compound loop (`13.8x–14.5x` follow-up within 24h)**, **(2) 3-channel cross-demo audience locking** (a single viral sports/pop creator won't run separate Men 35–54 / Women 25–44 polls / 55–75 `0%`-music PD channels cleanly), and **(3) authentic community polls + comment memory loops**.
- **Trademark Timing (Sole Prop Reality):** Filing 3 USPTO TEAS Plus trademarks (`~$350/class` = `~$1,050+` non-refundable) exposes owner public registrant data on USPTO TSDR *and* burns cash prematurely at 125 subs. **Hold USPTO filings until `LLC + EIN + CMRA` exist AND trailing monthly revenue exceeds `$1,000+` (`$10K+` run rate `[target]`)**, establishing clear common-law first-use dates in the meantime via archived video uploads and timestamps.
- **3-2-1 Off-Platform Archive / Backup (So One Account Suspension Never Kills Catalog):**
  - **Copy 1 (Local Hot):** Moth workstation NAS/NVMe: `scripts/`, `pilot_manifests/`, clean locked-voice `.wav` tracks, clean `1080x1920` masters, and `stats.json` history.
  - **Copy 2 (Private Off-Site Cloud `$0`):** **Cloudflare R2 Free Tier (`10 GB/mo`, `$0` egress — doubles cleanly as Brad's master delivery store bypassing `muse.ai` 403 block!)** storing encrypted/signed episode bundles + private Git repo (`videopress`/`Hawk3` scripts/manifests).
  - **Copy 3 (Monthly Cold Snapshot):** Encrypted external SSD (`1 TB` cold drive at Cherie's home) synced monthly of all rendered masters + voice WAVs + stats CSVs so losing YouTube/TikTok in an account glitch still preserves 100% of re-uploadable IP (e.g., ready for Podcast/B2B licensing or clean rebuild).

---

## [Cherie decision]
- `[Cherie decision]` Approve deploying **Cloudflare Zero Trust Access (`$0`)** over `<internal-stats>.pages.dev` and **unpublishing `bparlette.github.io/Hawk3`** right after Cloudflare Pages hub (`<neutral-hub>.pages.dev`) goes live? (**Adopt / Urgent** — closes both `github.io` surname leak and public `stats.json` `"Brad"/"Neon"` notes simultaneously)
- `[Cherie decision]` Flip `bparlette/Hawk3` and `bparlette/videopress` to **Private** (paired with `noreply` git emails going forward) once Brad's master links route via R2 / Cloudflare instead of GitHub raw/Pages? (**Adopt** / Keep public with scrubbed `stats.json`)
- `[Cherie decision]` Adopt **strict Fair-Use Defense Policy (`NEVER file Sole-Prop § 512(g) counter-notices with residential name/address; prioritize Tier-1/PD visuals on Golden Hour and diagrams`)** and hold USPTO trademarks until LLC + `$1,000/mo` revenue threshold? (**Adopt** / Reject)

# 25 · FORMAT PILOTS (PRODUCED, LIVE-VERIFIED & ENGINE-MANIFESTED)

> **Scope:** Fixes all Round 2 Item 2 & Item 6 failures cited in `ADJUDICATION-round2-1-10.md`: (1) verifies competitor channels with live HTTP-200 URLs checked `2026-12-13` and honestly reports overlaps rather than claiming "no competitor does this", and (2) delivers **three record-ready, full-length (`~50s [estimated]`, `<= 58.5s`) pilots** (1 distinct native format per channel), complete with live HTTP-200 primary sources, checked horizontal clip timestamps / `overlay_guard` verdicts (including a real clip rejection!), real `gates.py` verification (`engine-v2/proof/r3_pilots_gate_check.json`), runnable engine manifests (`engine-v2/proof/pilot_manifests/*.json`), per-clip rights posture, and pass/kill thresholds against Dec 13 `17:35 ET` actuals.

---

## 1. Honest Competitor Overlap Check (`2026-12-13`, Live HTTP Verified)

Round 2 overstated format uniqueness without checking active channels. Today's live check confirms several creators already own pieces of these lanes:

| Niche | Live Channel & Verified URL `[measured HTTP]` | What They Already Do | Honest Overlap & How Our Engine Pilot Differentiates |
|---|---|---|---|
| **Men 35–54 Nostalgia / Price History** | `@RecollectionRoad` (`https://www.youtube.com/@RecollectionRoad` — `HTTP 200`), `@DYR` (`https://www.youtube.com/@DYR` — `HTTP 200`; note `@DoYouRemember` = `HTTP 404`), `@WhoRemembers` (`https://www.youtube.com/@WhoRemembers` — `HTTP 200`), `@RealNostalgiaMemoryLane` (`https://www.youtube.com/@RealNostalgiaMemoryLane` — `HTTP 200`) | Retro grocery flyers, "What $20 Bought in 1985", vintage storefront & commercial slideshows | **Honest overlap:** Nostalgia grocery price comparisons are common! **Differentiation:** Instead of static dollar nostalgia ("milk was cheap!"), *Sticker-Price Time Machine* tests **specific items against exact CPI-U inflation math** (`2.67x` `CUUR0000SA0` benchmark `[measured]`) so viewers discover which staples beat inflation (eggs `+113%`) vs exploded past it (ground beef `+353%`), rendered with clean `diagram_card.py` comparisons. |
| **Women 25–44 Receipts / Consumer Audit** | `@HannahLouisePoston` (`https://www.youtube.com/@HannahLouisePoston` — `HTTP 200`), `@KellyGooch` (`https://www.youtube.com/@KellyGooch` — `HTTP 200`), `@AbbeyYung` (`https://www.youtube.com/@AbbeyYung` — `HTTP 200`), `@ShawnaRipari` (`https://www.youtube.com/@ShawnaRipari` — `HTTP 200`), `@LabMuffinBeautyScience` (`https://www.youtube.com/@LabMuffinBeautyScience` — `HTTP 200`) | Skincare ingredient/dupe audits, beauty "No-Buy" cost logs, brand-marketing critiques | **Honest overlap:** Itemized personal product haul receipts already thrive on long-form YT & Shorts. **Differentiation:** Our *Receipt Ledger / Split-Verdict* targets **policy-vs-checkout consumer squeezes** (FTC 16 CFR Part 464 loopholes, airline/resort fee loopholes) built as fast `<55s` **labeled ledger visuals + Tue/Fri 7 PM ET two-sided debate poll** rather than influencer lifestyle vlogs. |
| **55–75 Living-Memory History** | General history & classic TV shorts (`@RecollectionRoad`, etc.) | Broad montage reels, often using licensed pop-music beds or unverified web clips | **Differentiation (structural asset):** Strict **`0%` music playback** paired exclusively with high-res **`Public domain` NASA/archives stills (`2400–8104 px` `[measured]`)** and slow `1.7x` `<=15 CPS` captions (`Marty` `avocado_v2:vd2_warm_storybook` @85) — immune to Content ID audio claims while serving aging eyes cleanly. |

---

## 2. Gate Verification Summary (`engine-v2/proof/r3_pilots_gate_check.json`)

Every script + caption slate below was executed against `engine-v2/gates.py` (`check_title_name_first()`, `check_caption_cps()`, length & grammatical ending validation):

| Pilot ID | Channel | Word Count `[measured]` | Est. Spoken Duration `[estimated]` | Title Gate `[measured]` | Caption Gate (`max_cps_measured` / lines) `[measured]` | Ends Grammatically `[measured]` |
|---|---|---:|---:|---|---|---|
| `aid_pilot_sticker_price` | AiDiariesDaily (`Melody` @105, `2.75 wps` `[estimated]`) | `129` | `49.91s` (`<= 58.5s`) | `PASS` (`1989 vs 2026 Grocery...`) | `PASS` (`7.50 <= 21.0 CPS`, `<=2` lines) | `True` (`.`) |
| `gc_pilot_receipt_ledger` | Group Chat Replay (`Melody-GC` @92, `2.45 wps` `[estimated]`) | `124` | `53.61s` (`<= 58.5s`) | `PASS` (`48 Tickets Now Cost...`) | `PASS` (`5.88 <= 17.0 CPS`, `<=2` lines) | `True` (`?`) |
| `gh_pilot_still_capsule` | Golden Hour Rewind (`Marty` @85, `2.15 wps` `[estimated]`) | `103` | `50.91s` (`<= 58.5s`) | `PASS` (`Apollo 8 Looked Back...`) | `PASS` (`6.55 <= 15.0 CPS`, `<=2` lines) | `True` (`?`) |

---

## 3. Pilot 1 (AiDiariesDaily) — *Sticker-Price Time Machine*

- **Manifest:** `engine-v2/proof/pilot_manifests/aid_pilot_sticker_price.json`
- **Title (`check_title_name_first` PASS):** `1989 vs 2026 Grocery Run: Beef Up 353%, Eggs Only 113%`
- **Voice & Mix Lock:** `Melody` (`avocado_v2:melody`, speed `105`, target `-14.0 ± 0.4 LUFS`, low ambient bed `-28 LUFS`, AI Disclosure: **NO**).
- **Layout Preset (`action_track_plus_diagram`):** Full-bleed vertical grocery tracking (`0:00–0:15` & `0:30–0:38`) + `diagram_card.py` **1989 vs 2026 BLS Price Comparison Chart** (`0:15–0:30` & `0:38–0:50`). Note: horizontal KVUE clip has thin `4:3` black VHS pillarboxes on far left/right (`p1_kvue_s1_f.jpg` inspected visually); `1080x1920` center-track crop eliminates pillarboxes cleanly (`letterbox_fraction = 0.0`).

### Live-Verified Primary Data (`api.bls.gov` Public API v1, Checked `2026-12-13` HTTP 200)
| Series ID (`api.bls.gov/publicAPI/v1/timeseries/data/`) | Nov 1989 (`M11`) `[measured]` | Nov 2026 (`M11 latest`) `[measured]` | Change Multiple `[measured]` | Verdict vs Headline CPI (`2.67x`) |
|---|---:|---:|---:|---|
| `CUUR0000SA0` (CPI-U All Items) | `125.9` | `336.040` | `2.67x` (`+166.9%`) | Benchmark |
| `APU0000708111` (Eggs Grade A Large / doz) | `$1.080` | `$2.301` | `2.13x` (`+113.1%`) | **Cheaper** than `$2.88` CPI benchmark |
| `APU0000702111` (White Bread / lb) | `$0.676` | `$1.875` | `2.77x` (`+177.4%`) | Tracked general CPI |
| `APU000074714` (Gasoline Regular Unleaded / gal) | `$0.999` | `$3.948` | `3.95x` (`+295.2%`) | `1.48x` above CPI trend |
| `APU0000703112` (Ground Beef / lb) | `$1.491` | `$6.761` | **`4.53x` (`+353.5%`)** | **`1.70x` above CPI trend** |

### Source Clip Verification & Honest Rejection Note
- **Rejected clip:** `https://www.youtube.com/watch?v=eCyKpFZnCBg` (`WDEF 1983 Grocery`) failed `overlay_guard.evaluate_policy(crop_clean)` -> **`rejected_uncroppable`** (`clean_h_frac = 0.779`, mid-frame text overlays `[measured]`). **Excluded.**
- **Accepted clip (`-BoqIi9oF44`, KVUE 1992 Austin Grocery Shopping, `257s`, `1920x1080`):**
  - Cut 1 (`in=0:20`, `out=0:25`, `5.0s`): `overlay_guard` (`reject` & `crop_clean`) = **`clean_pass` (`0` overlays `[measured]`)**. Frame inspected (`p1_kvue_s1_f.jpg`): shopper walking down H-E-B aisle. **Rights note:** Third-party broadcast news archive; `<=5s` transform clip paired with heavy original BLS economic transformation reduces risk but is **NOT** rights-cleared PD (fair-use reliance, monetizable claim risk if KVUE matches video ID). Cut 2 (`in=0:50`, `out=0:55`, `5.0s`): `crop_clean [58, 720]` strips overhead ceiling banner.

### Record-Ready Script (`129` words, `49.91s [estimated]`)
> In November 1989, one dollar bought a gallon of gas, and a pound of ground beef cost a buck forty-nine.
> Check the official Bureau of Labor Statistics ledger thirty-seven years later.
> Overall consumer prices climbed two-point-six-seven times from 1989 to November 2026.
> So a normal inflation rate should land a dozen large eggs near two dollars and eighty-eight cents today.
> They actually sit lower, at two dollars and thirty cents a dozen.
> White bread stayed close too, rising from sixty-eight cents to a buck eighty-eight.
> Unleaded gas nearly quadrupled, from ninety-nine cents to three-ninety-five.
> Then there is ground beef. One-forty-nine a pound became six dollars and seventy-six cents — a three-hundred-fifty-three percent jump, nearly double headline inflation.
> The family grill took the biggest hit in the whole grocery cart.

### Baseline & Pass / Kill Thresholds
- **Dec 13 AiDiaries Baselines (`stats.json` `17:35 ET` `[measured]`):** YT Shorts `~3.1K` typical recent ep, TT catalog median `208`, IG `~127`, FB median `292`.
- **Pass Bar (`>= 2/3` surfaces at `72h` `[target]`):** YT `>= 3,500` views + APV `>= 72%`; Comments `>= 10` debating prices; `0` Content ID claims.
- **Kill Bar:** `< 1,500` YT views or `< 62%` APV across 2 consecutive *Sticker-Price* tests -> drop diagram format and retain pure narrative nostalgia.

---

## 4. Pilot 2 (The Group Chat Replay) — *Receipt Ledger / Split-Verdict*

- **Manifest:** `engine-v2/proof/pilot_manifests/gc_pilot_receipt_ledger.json`
- **Title (`check_title_name_first` PASS):** `$48 Tickets Now Cost $48 — So Why Are Resorts Still Dodging?`
- **Voice & Mix Lock:** `Melody-GC` (`avocado_v2:melody`, speed `92`, `-14.0 ± 0.4 LUFS`, crisp spoken clarity, `overlay_guard` `reject`-default, AI Disclosure: **NO**).
- **Debate Poll Tie-In (Tue/Fri 7 PM ET lock):** *"Should federal all-in pricing ban optional airline seat fees and delivery app markups next? [Yes, price everything upfront] / [No, keep base tiers separate]"*

### Live-Verified Primary Sources (`2026-12-13`)
- `https://www.federalregister.gov/documents/2025/01/10/2024-30293/trade-regulation-rule-on-unfair-or-deceptive-fees` (`HTTP 200`, Federal Register **16 CFR Part 464**, published Jan 10, 2025, effective May 12, 2025: mandates upfront total pricing on live-event tickets & short-term lodging, excluding government taxes/optional add-ons).
- `https://www.federalregister.gov/documents/2026/04/16/2026-07473/rule-on-unfair-or-deceptive-fees-in-online-food-delivery-services` (`HTTP 200`, Federal Register **Apr 16, 2026**: fee rulemaking extending to online food delivery).
- **Clip (`aZ7QuTD8x9U`, ABC10 Dollars & Sense, `121s`, `1920x1080`):** `in=0:08`, `out=0:13` (`5.0s`). Inspected `p2_sub_f1.jpg`: clean `16:9` anchor frame, **ZERO chyrons**, **`overlay_guard reject = clean_pass` (`0` overlays `[measured]`)**. Paired `0:05–0:54` with 3 custom-rendered `diagram_card.py` **Itemized Checkout Ledger Cards** (`$48 Base -> $71 Drip Fees` vs `Mandatory vs Optional Loophole` `[100% original graphics, 0 DMCA exposure]`).
- **Honest Note / Visual Caution:** Anchor clip (`0:08–0:13`) should stay strictly `<= 5.0s` as the opener hook and NEVER be looped over a static 40s monologue; our ledger cards hold Beats 2–4 visually dynamic (`1080x1920` native).

### Record-Ready Script (`124` words, `53.61s [estimated]`)
> Four tabs open for concert tickets, and three times at checkout a forty-eight dollar seat turns into seventy-one with mystery fees.
> Here is the receipt ledger nobody puts on the homepage.
> Under Federal Trade Commission Rule 16 CFR Part 464, mandatory ticket and hotel fees must now appear in the very first price you see.
> No more hiding cleaning charges or convenience surcharges until you type a card number.
> That single enforcement push also expanded toward online food delivery markups in April 2026.
> Still, optional seat-selection upgrades and last-screen taxes sit outside the sticker rule, which leaves half the group chat paying extra anyway.
> Verdict in the group chat tonight: are upfront totals saving you cash, or are apps just raising the base price?

### Baseline & Pass / Kill Thresholds
- **Dec 13 GC Baseline (`stats.json` `17:35 ET` `[measured]`):** `gc01` `416` views, `26` likes (`6.25%` like rate), `2` comments, `1` sub.
- **Pass Bar (`72h` `[target]`):** YT `>= 500` views, comment rate `>= 1.5%` (poll-tie arguments in comments!), zero `overlay_guard` rejects.
- **Kill Bar:** `< 200` YT views or `< 2` comments despite debate prompt -> drop federal-rule framing and shift GC *Receipt Ledger* strictly to grocery/beauty/restaurant consumer bills.

---

## 5. Pilot 3 (Golden Hour Rewind) — *Still-Photo Time Capsule (0% Music, 100% PD)*

- **Manifest:** `engine-v2/proof/pilot_manifests/gh_pilot_still_capsule.json`
- **Title (`check_title_name_first` PASS):** `Apollo 8 Looked Back on Christmas Eve 1968 — And Changed Every Map`
- **Voice & Audio Lock:** `Marty` (`avocado_v2:vd2_warm_storybook`, speed `85`, target `-14.0 ± 0.4 LUFS`, **`0%` music playback — zero competing score**, captions `1.7x` high-contrast pills at `6.55 <= 15.0 CPS`, AI Disclosure: **NO**).
- **Scheduled Publish Anchor:** Hold for **Dec 24 (Christmas Eve anniversary)** or run earlier if Dec 18 rehearsal test needed (see 10-episode GH sprint in Item 4).

### 100% Public-Domain Verified Archival Stills (`commons.wikimedia.org`, Checked `2026-12-13` HTTP 200)
| Visual Beat (`50.9s`) | File & Verified Resolution `[measured]` | License `[measured]` | Canonical URL (`upload.wikimedia.org`) | Rights Risk |
|---|---|---|---|---|
| `0:00–0:11` (Liftoff) | `File:Apollo 8 Liftoff View (24246227076).jpg` (`5516x8104` portrait!) | `Public domain` (NASA) | `https://upload.wikimedia.org/wikipedia/commons/0/0d/Apollo_8_Liftoff_View_%2824246227076%29.jpg` | **Zero risk** (native vertical Hi-Res!) |
| `0:11–0:21` (Crew) | `File:Apollo 8 Crewmembers - GPN-2000-001125.jpg` (`6253x7955` portrait!) | `Public domain` (NASA) | `https://upload.wikimedia.org/wikipedia/commons/6/6e/Apollo_8_Crewmembers_-_GPN-2000-001125.jpg` | **Zero risk** (native vertical!) |
| `0:21–0:31` (Prep) | `File:Apollo 8 crew training.jpg` (`4092x4170`) | `Public domain` (NASA) | `https://upload.wikimedia.org/wikipedia/commons/c/c2/Apollo_8_crew_training.jpg` | **Zero risk** |
| `0:31–0:51` (Earthrise) | `File:NASA-Apollo8-Dec24-Earthrise.jpg` (`2400x2400`) | `Public domain` (NASA) | `https://upload.wikimedia.org/wikipedia/commons/a/a8/NASA-Apollo8-Dec24-Earthrise.jpg` | **Zero risk** |

### Record-Ready Script (`103` words, `50.91s [estimated]`)
> Three men left Earth on December twenty-first, nineteen sixty-eight, without a single photo of our whole planet from space.
> Frank Borman, Jim Lovell, and Bill Anders rode Apollo Eight toward the Moon.
> On Christmas Eve morning, during lunar orbit four, their window rolled past the gray horizon.
> There hung fragile blue ocean and white clouds, alone in black space, two hundred forty thousand miles from home.
> Anders grabbed color film and snapped one frame that stopped living rooms cold that night.
> They went to see the Moon, and gave us Earth for the first time.
> Where were you sitting on Christmas Eve 1968?

### Baseline & Pass / Kill Thresholds
- **Dec 13 GH Baseline (`stats.json` `17:35 ET` `[measured]`):** `gh01` Travolta live ~35 min -> `83` YT views, `1` like, `1` comment, `2` subs (FB primary cross-post live Dec 13 evening).
- **Pass Bar (`72h` `[target]`):** FB Reels `>= 500` views + `>= 8` nostalgia story comments (`"I was watching with my parents..."`); YT `>= 300` views, zero Content ID / music mismatch claims.
- **Kill Bar:** Static Ken-Burns photo capsules lose `> 5 pp` Stayed-to-Watch vs video-clip GH episodes on paired tests -> blend clean `<=5s` NASA/public-domain archival video (`ToHhQUhdyBY`, HTTP 200 NASA Video) at `t=0–5s` hook with PD stills for Beats 2–4.

---

## [Cherie decision]
- `[Cherie decision]` Approve Moth producing all 3 manifests cleanly on the locked voices (`aid_pilot_sticker_price`, `gc_pilot_receipt_ledger`, `gh_pilot_still_capsule` — scheduling GH Apollo 8 for Dec 21–24 anniversary window) with explicit `72h` Pass/Kill rules? (**Adopt** / Reject)
- `[Cherie decision]` Prioritize `100% Public-Domain Wikimedia Commons Stills + 0% Music` as Golden Hour Rewind's default pipeline format whenever PD stills exist (`0` Content ID risk), falling back to clean broadcast clips only when still photography lacks motion hook? (**Adopt** / Reject)
- `[Cherie decision]` Tie every Group Chat *Receipt Ledger* pilot directly to a 2-option Tue/Fri `7 PM ET` YouTube Community Poll (`debate flywheel`) rather than publishing standalone explainers? (**Adopt** / Reject)

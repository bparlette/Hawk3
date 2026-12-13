# Item 9 — Cross-Channel Funnel System (3 Channels, 5 Live Surfaces)

> **Live Channel Reality (Dec 13, 2026):**
> - **AiDiariesDaily** (`@AiDiariesDaily`, `UCP_WY99nEsutFnaLGyfsKxA`) — Men 35–54 (`~113` subs, `33.2%` aged `55+`, `21.2%` female `[VERIFIED]`) — Lead: **Melody**
> - **The Group Chat Replay** (`@TheGroupChatReplay`, `UC7YfXyDN8wJnsNpx-ARCCjQ`) — Women 25–44 (Ep 1 live Dec 13; **phone verification pending** `[VERIFIED BRANDS.md]`) — Lead: **Melody-GC**
> - **Golden Hour Rewind** (`@GoldenHourRewindDaily`, `UCan7zJGKkO_M3FgpKd-AUVg`) — Adults 55–75 (rebranded live Dec 13; content goes direct) — Lead: **Marty**
> - **Live Distribution Surfaces (5 ONLY):** YouTube, Facebook, TikTok, Instagram, Threads (**X + Snapchat FROZEN Dec 13 — excluded**).
>
> **Core Rule:** Same moment may run across 2+ channels ONLY with a full demographic recut (`voice, framing precision, hook, title, captions, verdict`). **Never identical file; never same clip same week.** All mechanics tagged **`[Moth]`**, **`[Brad]`**, **`[both]`** with estimated **accept-prompt cost** and `[VERIFIED]` / `[ESTIMATE]` labels.

---

## 1. Ranked Funnel Map (All 6 Directed Pairs)

| Rank | Directed Funnel Pair | Expected Conversion (`[ESTIMATE]`) | Evidence & Audience Bridge | Strategic Verdict |
| :---: | :--- | :---: | :--- | :--- |
| **1** | **`AiDiariesDaily -> Golden Hour Rewind`** | **`2.0% – 4.5%` CTR** *(warm nostalgia overlaps)* | **`[VERIFIED]` `33.2%` of AiDiaries viewers are ALREADY `55+`** (`19.3%` 55–64, `13.9%` 65+). They already click `Moranis` (`21K YT`) & `Ed O'Neill` (`2.2K FB`) and immediately binge 60s/70s classics on Marty's show. Zero cannibalization (separates 55+ TV nostalgia off AiDiaries!). | **PUSH HARD (Primary Engine)** |
| **2** | **`AiDiariesDaily -> The Group Chat Replay`** | **`0.8% – 1.8%` CTR** | `[VERIFIED]` **`21.2%` of AiDiaries audience is female**, fed daily by your locked **`[WOMEN-35+ PICK]`** slot (*Lady Gaga*, *marriage comedy*, *Sandra Bullock*). Converting 1 in 50 female viewers builds high-CPM skincare/beauty browse seeds cleanly. | **PUSH MODERATE** |
| **3** | **`The Group Chat Replay -> Golden Hour Rewind`** | **`0.8% – 1.5%` CTR** *(via mom/family shares)* | Women 25–44 constantly tag or forward 70s classics (*Dolly Parton*, *Dirty Dancing*, *Handwritten Recipe Cards*) to their mothers/aunts (`"Wait—send this to your mom"`). Pure viral household hand-off. | **PUSH MODERATE (Family Share)** |
| **4** | **`The Group Chat Replay -> AiDiariesDaily`** | **`0.4% – 1.0%` CTR** | Works **strictly** on household/auto/tool crossovers (*Home Inspector $18K mistake*, *Costco $1.50*, *Target parking rule*) framed as *"send this to your husband/partner"*. Do NOT push sports/boxing onto Group Chat viewers! | **SELECTIVE PARTNER SHARE ONLY (`<=1× / 2 wks`)** |
| **5** | **`Golden Hour Rewind -> AiDiariesDaily`** | **`0.3% – 0.7%` CTR** | `55–64` younger boomers (`"1978–88 bridge"`) enjoy 80s movies (*Rocky*, *Star Wars*, *Top Gun*) and MLB/NFL ejection classics, **but** aggressive cross-promo disrupts cozy CTV sessions. | **PASSIVE ONLY** (End Screen / Shelf) |
| **6** | **`Golden Hour Rewind -> The Group Chat Replay`** | **`< 0.2%` CTR** | Largest demographic & aesthetic mismatch (`55–75` calm TV vs `25–44` beauty/dating verdicts). Pushing this breaks trust on Golden Hour and confuses both recommendation graphs. | **DO NOT PUSH (Shelf Link Only)** |

---

## 2. YouTube Mechanics Per Surface (Verified Constraints + Templates)

| Surface | Verified YouTube Behavior (`[VERIFIED]`) | Exact Implementation & Prompts/Wk (`[Moth]`) |
| :--- | :--- | :--- |
| **Shorts `Related Video`** | Platform restriction: `Related Video` **ONLY links to a video on the SAME channel** (cannot link cross-channel!). | Always wire `Related Video` -> **same channel's latest Sunday Recap or Wednesday Spotlight** (which *can* cross-link via End Screens = the **2-Hop CTV Funnel**). **`0` prompts** via batched Playwright sweep. |
| **Pinned Comments** | External URLs in Shorts comments have been non-clickable since Aug 2023, **but `@ChannelHandle` mentions ARE clickable blue pills** straight to the sibling channel! **CRITICAL PREREQUISITE (`BRANDS.md`):** **Complete 1-time phone verification on `@TheGroupChatReplay` (`UC7YfXyDN8wJnsNpx-ARCCjQ`) and verify `@GoldenHourRewindDaily`** — custom thumbs + pinned comments stay blocked until verified! | Strict locked format (`1` short sentence, `0` emojis, `[Moth]` API `commentThreads.insert` -> **`0` ongoing prompts**, `1` phone-OTP card once). Use ONLY on cross-over topics (`<=2×/wk` per pair). |
| **End Screens & Timed Info Cards (`Wed Spotlight` + `Sun Recap`)** | Long-form (`>=25s`) allows up to 4 clickable End Screen elements (`15–20s` tail) + up to 5 timed Info Cards per video—and **can link directly to sibling-channel playlists or videos**. | **Mandatory Template (`0` prompts via Studio template clone):** Top-left `End Screen` = **Same-channel next Recap/Spotlight**; Top-right `End Screen` = **Sibling Bridge Video/Playlist** (`AiD -> Golden Hour` on Sunday/Wed!). Place `1` timed **Info Card** cleanly at Marty's nostalgia segment inside AiDiaries Recaps (`"Full 70s deep dives on @GoldenHourRewindDaily"`). |
| **Cross-Channel Bridge Playlists** | YouTube playlists natively support videos across **any** channels and autoplay continuously on Living-Room CTV. | Build **1 mixed Bridge Playlist per channel** (`"60s & 70s Classics With Marty"` on `@AiDiariesDaily` interleaving `2` AiDiaries 80s/90s videos -> `6` `@GoldenHourRewindDaily` uploads). **`0` prompts/wk** once created (`playlistItems.insert` API). |
| **Channel Home Shelf, Trailer & About** | Featured Channels section sits at the bottom of Home tab; clickable links in Channel Description work everywhere. | Add `"Sister Channels"` shelf listing all `2` siblings on Home tabs (`AiD -> GH + GC`, `GC -> AiD + GH`, `GH -> AiD`). Trailer on each = `60s` Channel Welcome / Best Weekly Recap (`0` prompts ongoing). |
| **Community Tab Polls** | Yes—image & text Community Polls **still receive non-subscriber Home Feed algorithmic testing** even at `~117` subs! Pure text updates flop; polls get 5–20× votes vs comment counts. | Run **`2× / week` debate polls ONLY** (`0` spam flyers!) — embed `@SiblingHandle` naturally inside a real nostalgia/etiquette poll (`0` cards in persistent browser batch). |

### Exact Locked-Style Pinned Comment Templates (`1` Short Sentence, `0` Emojis — `[Moth]`)
* **`AiD -> Golden Hour`:** `Loved this 70s flashback — watch daily classic TV and oldies stories on @GoldenHourRewindDaily.`
* **`AiD -> Group Chat` (`[WOMEN-35+ PICK]` days):** `Share this verdict with your group chat or catch daily relationship takes on @TheGroupChatReplay.`
* **`Group Chat -> Golden Hour`:** `Send this to your mom — more 60s and 70s stories live on @GoldenHourRewindDaily.`
* **`Group Chat -> AiDiaries` (Partner hacks):** `More garage and home fixes like this live daily on @AiDiariesDaily.`

---

## 3. Cross-Promo Policy & 3 Content-First Bridge Scripts

* **HARD KILL: Zero Pure Promo Ads.** A standalone *"Hi guys, follow our new channel!"* Short without a viral story destroys `Viewed-vs-Swiped` (`<35%` `[ESTIMATE]`), triggers `reused-content` repetition flags if templated, and burns subscriber trust.
* **What Beats Promo Ads: Content-First Bridge Shorts (`<= 1× / week` per active pair) `[Moth]`:** Run a full-strength, high-retention episode for *the host channel's* demographic that naturally hands off on the final `3.5s` sentence + clickable pinned `@Handle` (using a **different topic/moment** than the sibling upload that week, obeying the zero same-week clip rule!).

### 3 Sample Bridge Scripts (Locked Channel Voices)
1. **Melody (`@AiDiariesDaily`, speed `105` -> Funnel #1 to `@GoldenHourRewindDaily`):**
   > `"Before *Emergency!* hit TV in nineteen seventy-two, almost no city outside L.A. even allowed paramedics in ambulances. Randolph Mantooth and Kevin Tighe literally helped pass real EMS laws—and put their helmets straight into the Smithsonian. `[220ms]` Want more 70s TV mysteries with Marty? Tap the comment below for Golden Hour Rewind—did you watch Squad Fifty-One every `[loops -> "...before Emergency!..."]`"`
2. **Melody-GC (`@TheGroupChatReplay`, speed `92` -> Funnel #3 to `@GoldenHourRewindDaily`):**
   > `"The best dessert in your entire family isn't hiding on a food blog behind nineteen ads—it's stained with vanilla on an index card inside your mother's recipe tin. `[200ms]` Honestly? Text your mom right now asking for a photo—and send her over to Golden Hour Rewind in the pinned comment before `[loops -> "...the best dessert..."]`"`
3. **Marty (`@GoldenHourRewindDaily`, speed `85` -> Subtle Shelf Funnel #5 to `@AiDiariesDaily`):**
   > `"Forty-nine years before digital race cams, James Garner refused stunt drivers inside that gold Pontiac Firebird and taught himself reverse J-turns cleanly on California asphalt. `[350ms]` If you enjoy eighties stunt cars and classic sports grit, our sister channel AiDiariesDaily covers that era every afternoon. Ever see a cooler seventies TV car than `[loops -> "...James Garner..."]`"`

---

## 4. Off-YouTube Funnel (`[Brad]` — 5 Live Surfaces Only: FB / TT / IG / Threads)

* *(X & Snapchat are FROZEN Dec 13 — do NOT schedule posts, update bios, or waste Brad hours there.)*
* **Free Anonymous Bio-Hub Pick (`0` Cost, `0` Prompts, `100%` Anonymous):** Host a static 1-page **`Cloudflare Pages`** hub (or clean static directory) with 3 branded buttons + built-in UTM redirect routes (`hub.<domain>/gc`, `/gh`, `/ad`) — zero third-party Linktree branding, zero monthly fees, zero data-broker leakage, **`0` accept cards** once deployed (`[Moth]` builds once, `[Brad]` pastes static URL into bios).

| Surface | Profile Bio Link & Header | Per-Post Cross-Promo Rule (`[Brad]`) | Prompt Cost |
| :--- | :--- | :--- | :---: |
| **Facebook Pages** (`#1` 35–75 Funnel!) | Put sibling FB Page `@Mention` cleanly in About + **Pin ONE master "Three Shows, One Team" guide post** linking all 3 FB Pages & YouTube channels. | **Tag sibling FB Page cleanly in caption 1×/week** (`"More 70s stories daily at @GoldenHourRewindDaily"` — native FB `@Page` tags are clickable without algorithmic outside-link penalties!). Never put raw `youtube.com` URLs in Caption 1. | **`0`** (Meta Graph API) |
| **Instagram** | Multi-link Bio (`<=5` native links IG allows natively): `1)` Own YouTube Recap, `2)` Sibling Channel Highlight (`AiD <-> GC` or `GC <-> GH`), `3)` Cloudflare Hub. Keep **1 Story Highlight** named `"Sister Shows"`. | Never drop external URLs in Reel captions (non-clickable!). Put clickable **`@sibling.handle`** strictly inside **1 Story frame per week** + caption mention `<=1×/week`. | **`0`** (`Meta API`) |
| **TikTok** | Bio URL (unlocked at 1,000 business/creator or hub text in bio cleanly): clickable **`@siblinghandle`** right inside TikTok Bio text works natively at **0 followers!** (`More 70s -> @GoldenHourRewindDaily`). | Tag clickable `@siblinghandle` in comments only on `20K+` breakout videos (`<=1×/wk`). Keep `<1K` accounts clean of spammy cross-tags. | **`0`** (`WoopSocial`) |
| **Threads** *(Group Chat Focus)* | Bio points cleanly to `@TheGroupChatReplay` YouTube + hub. | Once weekly (`Sunday`), post a standalone native discussion thread quoting all 3 demographics (*"Men vs Women vs Parents argue: worst dinner bill habit"*), tagging `@ai.diaries.daily` & `@goldenhourrewinddaily` inside a self-reply! | **`0`** (`Threads API`) |

* **QR Code Rule (`[Moth]`):** **ZERO QR codes on any `1080×1920` Short** (nobody scans a screen inside the same phone!). Add a clean scannable QR code (`180×180px`, bottom-left clear of End Screens, pointing to sibling YT or Newsletter) **ONLY** on **`1920×1080` Golden Hour & AiDiaries CTV Long-Form End Screens** (`final 15s`), where living-room TV viewers actually hold phones in hand!

---

## 5. Funnel Cadence, Measurement Spec & First-2-Weeks Checklist

### Weekly Cadence (`[both]`)
* **Every Short:** Same-channel `Related Video` -> Sunday Recap / Wednesday Spotlight (`0` prompts).
* **Wednesday Spotlight & Sunday Recap:** `1` sibling End Screen + `1` timed nostalgia Info Card (`AiD -> GH`, `GC -> GH`, `AiD -> GC`).
* **Mon & Thu (`<=2×/wk` total):** Pinned clickable `@SiblingHandle` comment on highest-fit crossover Short only.
* **Tue & Sat:** Community Poll on `@AiDiariesDaily` (`1` mentioning `@GoldenHourRewindDaily`, `1` mentioning `@TheGroupChatReplay`).

### Attribution & 30/60/90-Day Decision Gates (`[both]`)
* **Exact UTM Tagging Standard (External -> YT & Off-Platform Hub):**
  `?utm_source=<src_channel>&utm_medium=<bio|pinned|endscreen|qr>&utm_campaign=<pair_id>` (e.g. `utm_source=aidiaries&utm_medium=qr&utm_campaign=ad_to_gh`).
* **YouTube Studio Traffic Metrics to Inspect Every Sunday (`[Moth]`):**
  1. `End screens` click-through rate (`Target >= 1.5%` on cross-channel End Screen slots).
  2. `Playlists` watch hours on Bridge Playlists (`Target >= 50 hrs/mo` within 60 days).
  3. `External` (Hub/FB bio clicks) + `Channel pages` clicks from Featured Channels.
  4. **Comment Audit:** Manual sample of new subs mentioning `"came from AiDiaries / Melody"`.
* **30 / 60 / 90-Day Keep vs Kill Rules (`[ESTIMATE]`):**
  - **Day 30:** If a pinned-comment pair gets **`>= 1.0%` click/reply signal** and causes **`0` retention dip** vs non-promo Shorts (`APV` delta `> -2%`), KEEP; if cross-promo Short `Viewed-vs-Swiped` drops **`> 5` pts** vs channel median, KILL spoken sign-offs and keep pinned `@Handle` only.
  - **Day 60:** Keep only pairs contributing **`>= 25` net sibling subs/month** or **`>= 40` long-form watch hrs/month**.
  - **Day 90:** Kill any pair generating `< 0.5%` End Screen CTR + zero measurable sub transfer (`Pair #6` already pre-killed!).

### First 2 Weeks Checklist (`Total Ongoing Cards = 0/wk`; `One-Time Setup Cards = ~3`)
1. **`[Moth]` (Day 1 — `1` card):** Complete phone verification on **`@TheGroupChatReplay`** (`UC7YfXyDN8wJnsNpx-ARCCjQ`) and verify **`@GoldenHourRewindDaily`** (`UCan7zJGKkO_M3FgpKd-AUVg`) so pinned comments & custom thumbnails unlock everywhere.
2. **`[Moth]` (Day 1–2 — `0` cards):** Add Featured Channels shelves + About cross-links + create `"60s & 70s Classics With Marty"` Bridge Playlist on `@AiDiariesDaily`.
3. **`[Moth]` (Day 2 — `1` card):** Deploy anonymous static 3-channel link hub on Cloudflare Pages (`$0/mo`, UTM-ready).
4. **`[Moth]` (Wed Dec 16 Spotlight + Sun Recap #2 — `0` cards):** Wire cross-channel End Screens (`AiD -> GH` & `GC -> GH`) + CTV corner QR code.
5. **`[Brad]` (Day 3–5 — `0–1` card):** Update TikTok bios (`@handle` clickable!), IG multi-link bios, and FB pinned sibling directory across the 4 live cross-post surfaces (skipping X & Snapchat).
6. **`[both]` (Day 7 & Day 14):** Audit cross-channel `Viewed-vs-Swiped` delta and Recap #2 End Screen clicks in Sunday metrics sync.

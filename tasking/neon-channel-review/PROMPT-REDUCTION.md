# Prompt-Reduction Scripting & Automation (`05-prompt-reduction.md`)

> **Goal:** Eliminate approval-card fatigue (`~15–25 cards/day -> 0–1 cards/day`) across Moth & Brad without sacrificing real account safety.
> **Blunt Premise:** Almost every card interrupting Cherie right now adds **zero** actual security — it exists only because file shares, dashboard refreshes, and Drive permissions are routed through interactive UI connectors instead of scoped API tokens and `git push`.

---

## 1. Before vs After Cards / Day (Verified Bottlenecks Ranked)

| Observed Card Source (`05-prompt-reduction.md`) | Executor | Before (Cards/Day) | After (Cards/Day) | Fix & Why Current Card Was Zero-Safety Friction |
| :--- | :---: | :---: | :---: | :--- |
| **1. Dashboard artifact re-share every 2h** (`~10/36h`) | `[Moth]` | `~6–8` | **`0`** | **Pure theater friction.** Git-hosted static `docs/dashboard.html` on GitHub Pages updates silently via `git push` -> permanent URL on Cherie's phone. |
| **2. Hosted-file uploads for Brad handoffs** | `[Moth]` | `~4–6` | **`0`** | Replaced by scoped S3/R2 bucket (`rclone`/`boto3` with env key) + Git manifest commit. Never expires mid-flight, never blocked like `muse.ai`. |
| **3. Google Drive permission tweaks via CLI** | `[Moth]` | `~2–4` | **`0`** | Eliminate Drive sharing completely for inter-Muse transfers; keep Drive solely as Moth's private raw backup archive. |
| **4. Mail sends (`aidiariesdaily@muse.ai`)** | `[both]` | `~2–5` | **`0–0.2`** | Handoffs & Brad metrics move 100% into Git JSON (`handoff.json`, `brad-daily.json`). Email is used **only** for daily failure digest (`alerts/`). |
| **5. GitHub connector reads/writes** | `[both]` | `0` *(already git)* | **`0`** | Keep using plain `git pull/commit/push` over SSH/PAT in bash — never interactive GitHub connector tools. |
| **6. Per-video / cross-post upload steps** | `[both]` | `~5–8` | **`0`** *(API + persistent Chrome)* | YouTube Data API v3 (`upload_yt.py`) + Meta Graph API (`FB/IG/Threads`) + TikTok Direct API/WoopSocial + 1 persistent Studio Playwright sweep for Related Video links. |
| **TOTAL INTERACTIVE CARDS / DAY** | **`[both]`** | **`~19–31 / day`** | **`0–1 / day`** | Only real destructive actions (deleting videos, spending cash, legal/copyright disputes, handle/billing changes) ever pause for a human tap. |

---

## 2. Publishing Automation Architecture (`[Moth]` — 3 Channels on YouTube)

### Official YouTube Data API v3 + Minimal Persistent Browser Sweep
1. **Upload, Metadata, Thumbnails, Playlists, Pinned Comments -> Official Data API v3 (`0` cards forever):**
   - Authorize **once** per channel (`@AiDiariesDaily`, `@TheGroupChatReplay`, `@GoldenHourRewindDaily`) using Installed-App OAuth 2.0 to store three long-lived `refresh_token` secrets locally (`~/.secrets/yt_oauth_<channel>.json`).
   - **Quota Math (`[VERIFIED]` YouTube API costs):**
     * Default free quota = `10,000 units/day` per Google Cloud project (`videos.insert` = `1,600 units` -> max **6** uploads/day/project!).
     * At `4 Shorts/day × 3 channels = 12 Shorts/day` (+ long-form recaps), one GCP project overflows immediately.
     * **Exact Fix:** Create **1 dedicated Google Cloud Project per channel** (`3` free projects -> **`30,000 units/day` immediately** = 6 uploads/day *each* channel with room for thumbnails `50` + playlist `50` + comments `50`), AND submit the free YouTube API quota increase form (`50,000 units/day`) + **API Compliance Audit** once so uploads can publish straight to `public` (note: unverified new GCP projects created after July 2020 lock API-uploaded videos to `private` until the free compliance audit passes, ~1–2 weeks).
   - **Reused-Content Risk Check:** YouTube evaluates video pixels, audio fingerprints, titles, and channel originality — **NOT** whether `videos.insert` or Studio web UI uploaded the MP4. API automation carries **zero** extra reused-content risk.
2. **What Data API v3 Still Cannot Set (Honest Gap -> 1 Daily `5-min` Script):**
   - YouTube Data API v3 does **not** expose Shorts **`Related Video`** picker or Long-Form **`End Screens`** (and cannot flip `private -> public` on pre-audit unverified GCP projects).
   - **Solution `[Moth]`:** Keep **one persistent logged-in Chromium user-data-dir profile** per YouTube brand account (`~/.chrome_profiles/yt_moth`) and run a single headless/headed Playwright script `studio_patch.py` once after each batch upload to wire `Related Video` + schedule `publishAt` + flip unverified `private` batches live -> **0 per-video prompt cards**.

### Ready-to-Wire YouTube Uploader Starter (`upload_yt.py` — `[Moth]`)
```python
#!/usr/bin/env python3
"""Zero-prompt YouTube Data API v3 uploader with idempotency ledger."""
import json, sys
from pathlib import Path
from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload

def publish_episode(channel_slug: str, meta_path: Path, ledger_path: Path):
    meta = json.loads(meta_path.read_text())
    ledger = json.loads(ledger_path.read_text()) if ledger_path.exists() else {}
    key = meta["idempotency_key"]
    if ledger.get(key, {}).get("youtube", {}).get("status") == "posted":
        print(f"SKIP already posted: {key}")
        return ledger[key]["youtube"]["url"]

    creds = Credentials.from_authorized_user_file(
        f"/home/moth/.secrets/yt_{channel_slug}.json",
        scopes=["https://www.googleapis.com/auth/youtube.upload",
                "https://www.googleapis.com/auth/youtube.force-ssl"],
    )
    if creds.expired and creds.refresh_token:
        creds.refresh(Request())

    yt = build("youtube", "v3", credentials=creds)
    body = {
        "snippet": {
            "title": meta["youtube"]["title"][:100],
            "description": meta["youtube"]["description"],
            "tags": meta["youtube"]["tags"],
            "categoryId": meta["youtube"]["category_id"],  # 17=Sports, 24=Entertainment
            "defaultLanguage": "en",
        },
        "status": {
            "privacyStatus": meta["youtube"].get("privacy", "private"),
            "publishAt": meta["youtube"].get("publish_at_iso"),
            "selfDeclaredMadeForKids": False,
            "containsSyntheticMedia": meta.get("ai_disclosure_required", False),
        },
        # Reserves 3/24h bell notification cap strictly for flagship/long-form!
        "notifySubscribers": bool(meta["youtube"].get("notify_subscribers", False)),
    }
    media = MediaFileUpload(meta["youtube"]["mp4_path"], chunksize=8*1024*1024, resumable=True)
    req = yt.videos().insert(part="snippet,status", body=body, media_body=media)
    resp = None
    while resp is None:
        _, resp = req.next_chunk()

    vid = resp["id"]
    url = f"https://www.youtube.com/shorts/{vid}" if meta.get("is_short", True) else f"https://www.youtube.com/watch?v={vid}"
    if meta["youtube"].get("pinned_comment"):
        yt.commentThreads().insert(part="snippet", body={
            "snippet": {"videoId": vid, "topLevelComment": {"snippet": {"textOriginal": meta["youtube"]["pinned_comment"]}}}
        }).execute()

    ledger.setdefault(key, {})["youtube"] = {"status": "posted", "id": vid, "url": url}
    ledger_path.write_text(json.dumps(ledger, indent=2))
    return url
```

---

## 3. Cross-Post Batching (`[Brad]` — One Scripted Pass, Zero Per-Platform Cards)

| Platform | Automated Route (`0` Cards/Post) | Where Platforms Force a Human (Irreducible) |
| :--- | :--- | :--- |
| **Facebook Reels & Page** | **Official Meta Graph API** (`POST /{page-id}/video_reels` via permanent System User Token -> `0` cards). | Initial Business Portfolio App Review / Page 2FA setup once. |
| **Instagram Reels** | **Meta Graph API** (`/{ig-user-id}/media` -> `media_type=REELS`, passes `video_url` from R2 presigned URL + `thumb_offset` or `cover_url` + `share_to_feed=true`). | First-time Professional Account link to FB Page; manual composer ONLY if attaching trending in-app copyright audio (`1%` bed workaround!). |
| **Threads** | **Meta Threads API** (`/{threads-user-id}/threads` + `threads_publish` + 2nd call `reply_to_id` after `120s` holding URL/credit!). | One-time OAuth grant (`threads_basic`, `threads_content_publish`). |
| **TikTok** | **TikTok Content Posting API** (`v2/post/publish/video/init/` Direct Post once audited) OR scripted **WoopSocial API/queue** already wired. | One-time app audit OR occasional SMS/captcha check on mobile login; commercial sound library picks. |
| **X & Snapchat** | **DROP MANUAL WORK** (`REVIEW.md` Flag #5). Keep X strictly as optional zero-touch API text/reply only if already authed; kill Snapchat Spotlight manual browser card burns. | Frequent aggressive anti-bot captchas + app bans -> negative ROI on Brad time. |

* **`[Brad]` Key Insight:** Because Meta Graph API (`IG + FB + Threads`) pulls `video_url` directly via HTTPS rather than reading local desktop files, **`Cloudflare R2` presigned GET URLs let Meta ingest every reel server-to-server in seconds without touching Brad's browser uploads!**

---

## 4. Dashboard Without Per-Refresh Approval (`[Moth]`)

* **Kill Today:** Re-sharing a new dashboard artifact card every 2 hours (`~10 cards/36h` where 2 already timed out).
* **Replacement (`0` cards forever):**
  1. One static single-file `docs/index.html` in `Hawk3` (or `videopress` / dedicated private-dashboard Cloudflare Pages URL if metrics stay internal — **NOTE on Anonymous Public Privacy Rule:** never publish confidential revenue/channel ops on a *public* `bparlette.github.io` page! Deploy `docs/` on **Cloudflare Pages + free Cloudflare Access PIN/email**, OR push `docs/dashboard.html` into a **private** repo viewed via authenticated local/browser bookmark -> keeps `0` approval cards AND `100%` privacy compliance!).
  2. Every `2h` cron (`aidiaries-viral-check`) runs `publish_dashboard.sh`: updates `stats.json` -> `git add stats.json && git commit -m "stats" && git push` (`0` approval cards; instant phone refresh!).

---

## 5. Handoff Transport: Git Metadata + R2 Binary Bucket (`[both]`)

| Option | File Size Limit | Approval Cards | Expiry / Blocking | Verdict |
| :--- | :---: | :---: | :--- | :--- |
| **Hosted file shares / `muse.ai` links** | Any | `1 card / file` | Blocked in Brad's browser + expires | **KILL IMMEDIATELY** |
| **Google Drive CLI shares** | Any | `1 card / chmod` | Permission churn | **KILL FOR HANDOFFS** (Archive only) |
| **Git `Hawk3` alone** | `< 25MB/file` (repo bloat!) | `0` | Fast, permanent, bloat risk on `50MB` MP4s | **USE FOR ALL JSON/TEXT/THUMBNAILS ONLY** |
| **Git JSON Manifest + Private `Cloudflare R2` Bucket (`rclone` / `boto3`)** | Unlimited (`10 GB` free, **`$0` egress!**) | **`0`** (scoped R2 S3 key in env) | Presigned URL `24h` TTL generated cleanly by Python at pull time -> never stale! | **WINNER — Build First** |

### Starter R2 Handoff Helper (`handoff_sync.py` — `[both]`)
```python
#!/usr/bin/env python3
"""Moth uploads platform MP4s -> R2 (0 cards); Brad fetches by key -> local tmp (0 cards)."""
import os, boto3

def r2_client():
    return boto3.client(
        "s3",
        endpoint_url=f"https://{os.environ['R2_ACCOUNT_ID']}.r2.cloudflarestorage.com",
        aws_access_key_id=os.environ["R2_ACCESS_KEY"],
        aws_secret_access_key=os.environ["R2_SECRET_KEY"],
    )

def push_asset(local_path: str, r2_key: str, bucket="vp-handoff"):
    r2_client().upload_file(local_path, bucket, r2_key, ExtraArgs={"ContentType": "video/mp4"})
    return r2_client().generate_presigned_url(
        "get_object", Params={"Bucket": bucket, "Key": r2_key}, ExpiresIn=86400
    )

def pull_asset(r2_key: str, dest_path: str, bucket="vp-handoff"):
    r2_client().download_file(bucket, r2_key, dest_path)
```

---

## 6. Standing Approvals Policy & Failure State Machine (`[both]`)

### Standing Approval Boundary (Safety vs Busywork)
| **Pre-Approve Once (Scoped / Revocable — ZERO Daily Cards)** | **ALWAYS Require Human Accept (`100%` Hard Gate)** |
| :--- | :--- |
| `git pull / commit / push` inside `Hawk3` & `videopress` `main` | Deleting ANY published video or wiping a channel (`Diario` / `TinyVsReal` level) |
| `Cloudflare R2` `PutObject` / `GetObject` inside `vp-handoff` bucket | Changing YouTube/IG/TikTok handles, channel names, passwords, 2FA, or AdSense/banking |
| YouTube Data API `videos.insert` + `Meta Graph API` Reel publish passing `scan.py` + `ffprobe` + Beat-Sync gate | Spending money (clip licensing, paid boosts, SaaS billing) |
| Replying to viewer comments via `reply_guard.py` (1 short sentence, zero emojis, regex toxicity filter) | Appealing or responding to ANY copyright strike, defamation notice, or advertiser suitability appeal |
| Updating private `stats.json` dashboard + writing `metrics/brad-daily-*.json` | Publishing any new pillar or video flagged `ai_disclosure_required: true` on first test |

### Failure State Machine (No Silent Stalls, No Duplicate Posts)
1. **Per-Platform Atomic States (`state/post-ledger.json`):** `queued` -> `claimed (expires +20m)` -> `uploaded_private` -> `verified` -> `posted` | `retry_1` | `failed_needs_human`.
2. **Timeout / Expired Approval / Unknown Upload Outcome:**
   - **Never retry blindly** on upload timeout (`risk of double-post!` `[both]`): run a **deterministic read-back query first** (`YT videos.list(mine=True)` matching title prefix, `IG /{ig-id}/media` recent list matching caption prefix). If found live, mark `posted` retroactively and proceed!
   - If genuinely absent after 1 verification read, retry **once** cleanly; if still failing, mark `failed_needs_human`, append **1 concise bullet** to `alerts/needs-human.md` (triggering at most **1 batched morning/evening summary** for Cherie), and **move straight on to the next queued episode** so later slots NEVER stall behind one broken post!

### Build Order (3 Hours Total -> `~95%` Card Elimination)
1. **Hour 1 `[Moth]`:** Move Dashboard off 2h artifact shares to private repo / Cloudflare Access static `docs/stats.json` push (`-7 cards/day` instantly!).
2. **Hour 2 `[both]`:** Provision 1 free `Cloudflare R2` bucket (`vp-handoff`) + `handoff_sync.py` + git `handoff.json`, killing all hosted file cards, Drive shares, and `muse.ai` broken links (`-8 cards/day` instantly!).
3. **Hour 3 `[Moth]` + `[Brad]`:** Wire `upload_yt.py` (1 GCP project/channel) + `Meta Graph API` (`IG/FB/Threads` via R2 presigned URL) + 1 daily Playwright `Related Video` pass (`-5 to -8 cards/day`).

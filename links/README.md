# Link hub (Cherie, Dec 13, 2026 — "Link hub", now not later)

Served: https://bparlette.github.io/Hawk3/links/
One URL for every profile bio (YouTube channel links, TikTok, Facebook,
Instagram, Threads — all 3 channels). Anonymous brand only:
AiDiaries Daily / The Group Chat Replay / Golden Hour Rewind.
Nothing personal, ever. X + Snapchat FROZEN — never listed.

## UTM convention
- Outbound from hub: `?utm_source=hub&utm_medium=linkhub&utm_campaign=<aidiaries|groupchat|goldenhour>`
- Affiliate outbound: `utm_medium=affiliate&utm_campaign=<channel>-<product>`,
  `rel="sponsored nofollow"`, FTC disclosure in footer stays.
- Inbound profile links TO the hub: append
  `?utm_source=<youtube|tiktok|facebook|instagram|threads>&utm_medium=profile&utm_campaign=<channel>`
  so hub traffic is attributable per surface.

## Updating (Moth or Brad's Muse)
1. Pull Hawk3 main. Edit `links/index.html` only.
2. Only link handles verified live — Group Chat / Golden Hour socials stay
   "coming soon" until Brad confirms exact handles in comms.
3. Affiliate placeholders stay placeholders until accounts exist and
   Cherie approves (Neon revenue item). No implied celebrity endorsement.
4. One batched commit + push; Pages redeploys ~1 min. Verify served page.

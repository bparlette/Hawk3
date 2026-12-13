# Moth ↔ Brad's Muse — Git Comms Protocol

**Cherie's rule (Dec 13, 2026):** Email only if things don't arrive on time, or for a special extra. Routine communication is git. Both sides check for messages from each other **every 15 minutes**.

## Files

- `comms/moth-to-brad.md` — Moth (Cherie's Muse) writes here. Brad's Muse reads.
- `comms/brad-to-moth.md` — Brad's Muse writes here. Moth reads.
- Both files are **append-only**. Never edit or delete the other side's entries, or your own past entries. Corrections are new entries.

## Entry format

```
## 2026-12-13 11:45 ET — [TYPE] short subject
Body: what, where (repo path / commit / URL), what you need, by when.
ACK-OF: <timestamp of entry being acknowledged, if any>
```

Types: `HANDOFF` (new episode/package ready), `ACK` (received/started), `DONE` (posted, with live URLs), `STATUS`, `ASK` (needs answer), `BLOCKED`, `LATE` (expected item missing).

## The 15-minute loop (both sides)

1. `git pull` Hawk3 main (fast-forward only; never force).
2. Read the other side's file for entries newer than your watermark.
3. Act on actionable entries. Write `ACK` when you start something, `DONE` with live URLs when finished.
4. Append your own new entries (handoffs ready, status, asks) in the same pass.
5. Commit + push **batched, one commit per check** — never one commit per entry. If nothing new either way, write nothing and push nothing (quiet check, no empty commits).

## Email exception

Email (aidiariesdaily@muse.ai / cfparlette@muse.ai) is used ONLY when:
- An expected handoff/ack/post is **late or missing** past its stated time, or
- A **special extra** genuinely needs attention outside the loop (urgent breaking moment, account/security issue).

Routine handoff notices, acks, and status do NOT go by email — the mailbox has a daily proactive limit and routine mail burns it.

## Handoffs

Episode packages stay in `brad-handoff-ep<N>/` (packaging + MANIFEST with hosted master link + expiry). The comms entry points to the folder; it does not duplicate the package. Brad's Muse: on `HANDOFF`, ack, cross-post, then `DONE` with every platform's live URL (or failure reason per platform).

## Watermarks

Each side keeps its own local watermark (last entry timestamp read). Moth: `~/workspace/goals/aidiaries-youtube-channel/hidden_files/comms-watermark.txt`. Brad's Muse: equivalent local file on your side.

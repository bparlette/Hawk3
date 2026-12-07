# Hawk3

**Hawk3 is the new home for game ships from December 2026 onward** — the successor to [Hawk2](https://github.com/bparlette/Hawk2).

Hawk2's demo registry closed at **#404 (Pixel Courier Dash)**. Hawk3's registry starts fresh:

- **Registry numbering starts at #405.**
- Games live under `games/<slug>/` and are served at `https://bparlette.github.io/Hawk3/games/<slug>/`
- The demo registry is `games.json` in this repo root (same format as the Hawk registry: `categories` + `games` with `id`, `title`, `path`, `category`, `orientation`, `note`).
- The demo index page is `index.html` in this repo root; it renders the registry.

Ships land on `main` only, batched, and are verified against the served Pages build after pushing.

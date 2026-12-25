# `neon_creatures` — Neon Swappable Creature Pack (Placeholder Cast)

Maps Neon's 10 expressive creatures to the 10 role slots without locking any permanent channel mascot:

| Role | Character | Silhouette | Core Abilities |
|---|---|---|---|
| `hero` | **Gloop** | Curled mint-lime slime droplet | `split, merge, roll, story_act, count` |
| `grid_specialist` | **Nori** | Sea-green onigiri rounded cube | `tile, stack, count, carry` |
| `physics_specialist` | **Pip** | Berry-pink fast marble seed | `roll, count, split, float` |
| `heavy` | **Crusty** | Coral-amber tank block | `stack, tile, carry, roll` |
| `light` | **Chirp** | Sunny-yellow tufted round bird | `float, roll, count, story_act` |
| `floater` | **Boo** | Pearlescent lavender wisp | `float, merge, refract, story_act` |
| `splitter` | **Inky** | Velvet-indigo octopus drop | `split, merge, carry, story_act` |
| `counter` | **Buzz** | Amber-gold winged bee pill | `count, float, roll, tile` |
| `beam_bender` | **Nutty** | Golden crystal acorn-gem | `refract, roll, stack, count` |
| `story_actor` | **Shroom** | Spotted crimson-cap mushroom buddy | `story_act, stack, carry, tile` |

- **100-Sprite Proof Hero:** `sprites/gloop/` (`ai-concept-sheet.png`, `sprite-sheet.png`, `sprites.json`, `individual/*.png`).
- **Swap command:** `./press render --id LS-0001 --character-pack neon_creatures`
- **Tiny-readability test (24px / 44px / 64px / 128px / 512px):** `./press verify --packs neon_creatures`

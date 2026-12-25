"""character-packs/primitive_shapes/characters.py — Python Cairo + Sprite Pack Entrypoint."""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

PACK_DIR = Path(__file__).resolve().parent
PACKS_ROOT = PACK_DIR.parent
if str(PACKS_ROOT) not in sys.path:
    sys.path.insert(0, str(PACKS_ROOT))

import shared_rig  # type: ignore

PACK_META: dict[str, Any] = json.loads((PACK_DIR / "pack.json").read_text(encoding="utf-8"))
CHARACTERS: dict[str, dict[str, Any]] = PACK_META["characters"]


def get_character_for_role(role: str = "hero") -> dict[str, Any]:
    cid = PACK_META["roles"].get(role, PACK_META["roles"]["hero"])
    return CHARACTERS[cid]


def draw_character(ctx, x: float, y: float, r: float, state: dict[str, Any] | None = None) -> None:
    st = state or {}
    cid = st.get("character_id") or PACK_META["roles"].get(st.get("role", "hero"), PACK_META["roles"]["hero"])
    spec = CHARACTERS.get(cid, CHARACTERS[PACK_META["roles"]["hero"]])
    shared_rig.draw_character_with_sprite_or_rig(ctx, PACK_DIR, spec, x, y, r, st)

"""
tests/test_press_and_packs.py — Character Pack Contract, Bad-Pack Failure Proof & CLI Tests
"""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from engine.bootstrap import ensure_venv_and_cairo

ensure_venv_and_cairo()

sys.path.insert(0, str(ROOT_DIR / "character-packs"))
import shared_rig  # type: ignore  # noqa: E402


class TestSwappableCharacterPacksAndPress(unittest.TestCase):
    def test_all_three_proof_packs_validate_and_pass_readability(self) -> None:
        for pid in ("primitive_shapes", "neon_creatures", "moth_mechanics"):
            res = shared_rig.validate_character_pack(ROOT_DIR / "character-packs" / pid)
            self.assertEqual(res["pack_id"], pid)
            for sz in ("24px", "44px", "64px", "128px", "512px"):
                self.assertTrue(res["readability"][sz]["readable"])

    def test_bad_pack_missing_draw_or_abilities_fails_loudly(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            bad_dir = Path(tmp) / "broken_pack"
            bad_dir.mkdir()
            # 1. Missing abilities & roles -> must fail ValueError
            (bad_dir / "pack.json").write_text(
                json.dumps({
                    "id": "broken_pack",
                    "name": "Broken",
                    "roles": {"hero": "x"},
                    "abilities": ["roll"],
                    "collider": "circle",
                    "restitution": 0.5,
                    "squash": 0.1,
                    "mass": 1.0,
                    "characters": {"x": {"id": "x", "name": "X"}},
                }),
                encoding="utf-8",
            )
            with self.assertRaises(ValueError):
                shared_rig.validate_character_pack(bad_dir)

            # 2. All roles & abilities present, but characters.py missing draw_character() -> must fail ValueError
            roles = {r: "x" for r in shared_rig.CANONICAL_ROLES}
            (bad_dir / "pack.json").write_text(
                json.dumps({
                    "id": "broken_pack",
                    "name": "Broken",
                    "roles": roles,
                    "abilities": list(shared_rig.CANONICAL_ABILITIES),
                    "collider": "circle",
                    "restitution": 0.5,
                    "squash": 0.1,
                    "mass": 1.0,
                    "characters": {"x": {"id": "x", "name": "X"}},
                }),
                encoding="utf-8",
            )
            (bad_dir / "characters.js").write_text("export const x = 1;\n", encoding="utf-8")
            (bad_dir / "characters.py").write_text("NOT_DRAW = 1\n", encoding="utf-8")
            with self.assertRaises(ValueError):
                shared_rig.validate_character_pack(bad_dir)

    def test_press_batch_dry_run_cli(self) -> None:
        p = subprocess.run(
            [str(ROOT_DIR / "press"), "batch", "--queue", "PROVEN_16", "--limit", "5", "--dry-run"],
            capture_output=True,
            text=True,
            check=True,
        )
        out = json.loads(p.stdout.strip().splitlines()[-1])
        self.assertEqual(out["count"], 5)
        self.assertTrue(out["dry_run"])


if __name__ == "__main__":
    unittest.main()

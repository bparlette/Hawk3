#!/usr/bin/env python3
"""Unit tests for tools/analytics/breakout_regression.py."""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import breakout_regression as br  # noqa: E402


class TestBreakoutRegression(unittest.TestCase):
    def test_spearman_pearson_and_auc_exact(self) -> None:
        xs = [10.0, 20.0, 30.0, 40.0, 50.0]
        ys = [1.0, 2.0, 3.0, 4.0, 5.0]
        self.assertEqual(br.spearman_rho(xs, ys), 1.0)
        self.assertEqual(br.pearson_r(xs, ys), 1.0)
        self.assertEqual(br.roc_auc(xs, [False, False, False, True, True]), 1.0)
        self.assertEqual(br.roc_auc(xs, [True, True, False, False, False]), 0.0)

    def test_maturity_filter_and_determinism(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            snap1 = {
                "facebook": {
                    "reels": [
                        {"episode": "immature1", "platform": "Facebook Test", "url": "u0", "views": 2, "retention_15s": 100.0, "retention_7s": 100.0, "net_follows_per_1k_views": 0.0},
                        {"episode": "ep1", "platform": "Facebook Test", "url": "u1", "views": 100, "retention_15s": 10.0, "retention_7s": 18.0, "net_follows_per_1k_views": 0.0},
                        {"episode": "ep2", "platform": "Facebook Test", "url": "u2", "views": 120, "retention_15s": 14.0, "retention_7s": 21.0, "net_follows_per_1k_views": 0.0},
                        {"episode": "ep3", "platform": "Facebook Test", "url": "u3", "views": 150, "retention_15s": 18.0, "retention_7s": 25.0, "net_follows_per_1k_views": 0.5},
                        {"episode": "ep4", "platform": "Facebook Test", "url": "u4", "views": 180, "retention_15s": 22.0, "retention_7s": 29.0, "net_follows_per_1k_views": 0.5},
                        {"episode": "ep5", "platform": "Facebook Test", "url": "u5", "views": 4000, "retention_15s": 42.0, "retention_7s": 54.0, "net_follows_per_1k_views": 3.5},
                        {"episode": "ep6", "platform": "Facebook Test", "url": "u6", "views": 9000, "retention_15s": 48.0, "retention_7s": 59.0, "net_follows_per_1k_views": 4.2},
                    ]
                }
            }
            (root / "2026-12-17-2315-ET.json").write_text(json.dumps(snap1), encoding="utf-8")

            r1 = br.analyze(root, None, min_views=50)
            r2 = br.analyze(root, None, min_views=50)
            self.assertEqual(r1, r2)

            surf = r1["surfaces"]["Facebook Test"]
            self.assertEqual(surf["immature_excluded"], 1)
            self.assertEqual(surf["mature_rows"], 6)
            self.assertEqual(surf["breakouts"], 2)
            self.assertEqual(surf["metric_predictors"]["retention_15s"]["roc_auc_5x_breakout"], 1.0)
            self.assertEqual(surf["metric_predictors"]["retention_15s"]["spearman_rho"], 1.0)

            md = br.render_markdown(r1)
            for banned in ("che" + "rie", "br" + "ad", "par" + "lette"):
                self.assertNotIn(banned, md.lower())


if __name__ == "__main__":
    unittest.main()

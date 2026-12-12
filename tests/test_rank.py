import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from collect_rank import normalize, refresh


def snapshot():
    return dict(windowStart="2026-12-05", windowEnd="2026-12-11", days=7, tiers={"all": 3},
                rise=[dict(username=f"test{i}", name="测试", followers=count,
                           gained=1000 + i, pct=12.5, approx=i == 1, spark=[10, 20])
                      for i, count in enumerate([9999, 10000, 100000])])


class RankTests(unittest.TestCase):
    def test_order_tiers_and_source_annotations(self):
        data = snapshot()
        data["rise"][0].update(summaryAt="2026-12-04", title="old", avatar="//example.org")
        data["rise"][1].update(summaryAt="2026-12-05", title="current", summary="brief")
        rows = normalize(data)["rise"]
        self.assertEqual([r["tier"] for r in rows], ["large", "mid", "small"])
        self.assertTrue(rows[1]["approx"])
        self.assertEqual(rows[1]["title"], "current")
        self.assertNotIn("title", rows[2])
        self.assertNotIn("avatar", rows[2])

    def test_reject_invalid_data(self):
        for changes in [dict(username="TEST1"), dict(username="bad/path"), dict(gained=999),
                        dict(followers=1000000), dict(pct=float("nan")), dict(spark=["bad"])]:
            data = snapshot()
            data["rise"][0].update(changes)
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                normalize(data)

    @patch("builtins.print")
    def test_failure_cannot_overwrite_last_good_data(self, log):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "rank.json"
            refresh(path, snapshot)
            original = json.loads(path.read_text())
            self.assertEqual(original, normalize(snapshot()))
            for changes in [dict(rise=[]), dict(days=8), dict(tiers={"all": 4}),
                            dict(windowStart="2026-12-04", windowEnd="2026-12-10")]:
                refresh(path, lambda: dict(snapshot(), **changes))
            def offline():
                raise TimeoutError()
            refresh(path, offline)
            self.assertEqual(json.loads(path.read_text()), original)
            self.assertIn("keeping last snapshot", log.call_args.args[0])

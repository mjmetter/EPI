"""The reference docs must agree with the scoring code and with each other."""

from __future__ import annotations

import csv
import unittest
from pathlib import Path

from epi.reports.productivity import _ENGINEERING_METRIC_CATEGORIES
from epi.scoring import CONTEXT_METRICS, METRIC_BANDS

ROOT = Path(__file__).resolve().parent.parent
UNBANDED = "—"


def _reference_rows() -> list[dict[str, str]]:
    with open(ROOT / "metrics_reference.csv", newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def _scoring_design_without_history() -> str:
    text = (ROOT / "SCORING_DESIGN.md").read_text(encoding="utf-8")
    return text.split("## Revision history", 1)[0]


class TestMetricsReference(unittest.TestCase):
    def test_metrics_reference_has_no_weight_columns(self):
        header = list(_reference_rows()[0])
        self.assertFalse([h for h in header if "weight" in h.lower()], header)
        self.assertNotIn("component", header)
        self.assertEqual(header[0], "dashboard_group")

    def test_metrics_reference_keys_match_code(self):
        rows = _reference_rows()
        keys = [r["metric_key"] for r in rows]
        self.assertEqual(len(keys), len(set(keys)), "duplicate metric_key")
        self.assertEqual(set(keys), set(METRIC_BANDS) | set(CONTEXT_METRICS))
        # dashboard_group is the label of the dashboard category that charts the metric
        group_of = {m: c["label"] for c in _ENGINEERING_METRIC_CATEGORIES for m in c["metrics"]}
        for row in rows:
            self.assertEqual(row["dashboard_group"], group_of[row["metric_key"]], row["metric_key"])

    def test_metrics_reference_banded_flag_matches_code(self):
        range_columns = ("concerning_range", "acceptable_range", "happy_range", "elite_range")
        for row in _reference_rows():
            key = row["metric_key"]
            banded = key in METRIC_BANDS
            self.assertEqual(row["banded"], "yes" if banded else "no", key)
            for column in range_columns:
                if banded:
                    self.assertNotEqual(row[column], UNBANDED, f"{key}.{column}")
                else:
                    self.assertEqual(row[column], UNBANDED, f"{key}.{column}")


class TestScoringDocs(unittest.TestCase):
    def test_no_weight_wording(self):
        """The composite score and its weights are gone; the docs must not describe them."""
        documents = {
            "metrics_reference.csv": (ROOT / "metrics_reference.csv").read_text(encoding="utf-8"),
            "SCORING_DESIGN.md": _scoring_design_without_history(),
        }
        for name, text in documents.items():
            lowered = text.lower()
            self.assertNotIn("weight", lowered, name)
            self.assertNotIn("redistribut", lowered, name)
            self.assertNotIn("confidence", lowered, name)


if __name__ == "__main__":
    unittest.main()

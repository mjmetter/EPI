"""Tests for import-incidents-csv — incident CSV → EPI manual YAML."""

from __future__ import annotations

import unittest

import yaml

from epi.importers.incidents import compute_month_stats, generate_yaml


def _inc(classification: str, impact: str = "", title: str = "x") -> dict:
    return {"classification": classification, "impact": impact, "Issue title": title, "comments": ""}


class TestComputeMonthStats(unittest.TestCase):
    def test_median_and_max_over_p0_p1_only(self):
        stats = compute_month_stats(
            [
                _inc("P0", "1h"),
                _inc("P1", "1h"),
                _inc("P1", "10h"),
                _inc("P2", "8days"),  # P2 durations reflect prioritisation, not response speed
            ]
        )
        self.assertEqual(stats["restore_time_median_hours"], 1.0)  # the mean would be 4.0
        self.assertEqual(stats["restore_time_max_hours"], 10.0)
        self.assertEqual(stats["durations_count"], 3)
        self.assertEqual((stats["sev1"], stats["sev2"], stats["sev3"]), (1, 2, 1))

    def test_no_p0_p1_is_zero(self):
        stats = compute_month_stats([_inc("P2", "3h")])
        self.assertEqual(stats["restore_time_median_hours"], 0.0)
        self.assertEqual(stats["restore_time_max_hours"], 0.0)

    def test_p0_without_duration_is_none(self):
        stats = compute_month_stats([_inc("P0", "ongoing")])
        self.assertIsNone(stats["restore_time_median_hours"])
        self.assertIsNone(stats["restore_time_max_hours"])

    def test_yaml_writes_null_not_None(self):
        text = generate_yaml("alpha", "2026-01", compute_month_stats([_inc("P0", "ongoing")]))
        self.assertNotIn("None", text)
        data = yaml.safe_load(text)
        self.assertIsNone(data["restore_time_median_hours"])
        self.assertIsNone(data["restore_time_max_hours"])
        self.assertNotIn("mttr_hours", data)

    def test_yaml_writes_both_keys(self):
        text = generate_yaml("alpha", "2026-01", compute_month_stats([_inc("P0", "1h"), _inc("P1", "3h")]))
        data = yaml.safe_load(text)
        self.assertEqual(data["restore_time_median_hours"], 2.0)
        self.assertEqual(data["restore_time_max_hours"], 3.0)


if __name__ == "__main__":
    unittest.main()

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


class TestDoraTerminology(unittest.TestCase):
    """DORA now has five metrics; EPI measures four of them, and its bands are its own."""

    DOCS = (
        "README.md",
        "SCORING_DESIGN.md",
        "CONTRIBUTING.md",
        "epi/reports/productivity.py",
        "epi/collectors/dora.py",
    )

    def test_docs_do_not_say_four_dora_metrics(self):
        for name in self.DOCS:
            # The revision history legitimately quotes the old wording
            text = (
                _scoring_design_without_history()
                if name == "SCORING_DESIGN.md"
                else (ROOT / name).read_text(encoding="utf-8")
            ).lower()
            self.assertNotIn("four dora", text, name)
            self.assertNotIn("4 dora", text, name)
            self.assertNotIn("dora 2024", text, name)

    def test_readme_describes_five_metrics_in_two_groups(self):
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        for phrase in (
            "five metrics",
            "change lead time",
            "deployment frequency",
            "failed deployment recovery time",
            "change failure rate",
            "deployment rework rate",
            "throughput",
            "instability",
            "https://dora.dev/guides/dora-metrics/history/",
            "https://cd.foundation/blog/2025/10/16/dora-5-metrics/",
        ):
            self.assertIn(phrase.lower(), readme.lower(), phrase)

    def test_scoring_design_says_bands_are_epis_own(self):
        text = _scoring_design_without_history()
        self.assertIn("EPI's own", text)
        self.assertIn("not DORA's performance clusters", text)

    def test_readme_recommends_developer_survey(self):
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        recommended = readme.split("## Recommended use", 1)[1].split("\n## ", 1)[0]
        self.assertIn("developer survey", recommended)
        self.assertIn("people tell you why", recommended)


class TestChatDisclosure(unittest.TestCase):
    def test_readme_chat_section_mentions_training_and_baked_in_key(self):
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        bullet_start = readme.index("- **Chat panel API key")
        bullet = readme[bullet_start : readme.index("\n\n", bullet_start)].lower()
        for phrase in (
            "every question",  # what is sent, and when
            "llm provider",
            "model training",
            "--show-contributors",
            "real key",  # a report with a key substituted in must not be published
        ):
            self.assertIn(phrase, bullet, phrase)
        # The Features bullet points at it
        features_line = next(line for line in readme.splitlines() if line.startswith("- **AI chat panel**"))
        self.assertIn("(#ci)", features_line)


if __name__ == "__main__":
    unittest.main()

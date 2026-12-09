"""Pure metric formulas shared by collectors, importers, scoring and reports.

No I/O and no heavy imports, so scoring and the report can use these without
pulling in the git/GitLab collectors.
"""

from __future__ import annotations

import statistics
from typing import Any


def compute_bugfix_share(classification: dict[str, int]) -> dict[str, Any]:
    """Share of bugfix commits among feature + bugfix commits, from a commit classification.

    Not DORA's deployment rework rate (unplanned deployments to fix a user-facing problem);
    it is a plain count of commits classified as bugfix. Context only, never banded.
    `percentage` is None when there were no feature or bugfix commits.
    """
    bugfix = classification.get("bugfix", 0)
    feature_plus_bugfix = classification.get("feature", 0) + bugfix
    return {
        "percentage": round(bugfix / feature_plus_bugfix * 100, 1) if feature_plus_bugfix > 0 else None,
        "bugfix_count": bugfix,
        "feature_plus_bugfix": feature_plus_bugfix,
        "source": "commit",
    }


def compute_commit_intentionality(classification: dict[str, int]) -> float | None:
    """% of classified commits that are feature, bugfix or test work; None without commits."""
    total = sum(classification.values())
    if total <= 0:
        return None
    intentional = classification.get("feature", 0) + classification.get("bugfix", 0) + classification.get("test", 0)
    return round(intentional / total * 100, 1)


# Manual-YAML keys renamed since older files were written: old key → new key.
# mttr_hours was a mean; it is read as the median until the month is re-collected.
LEGACY_MANUAL_KEYS: dict[str, str] = {"mttr_hours": "restore_time_median_hours"}


def migrate_legacy_manual_keys(data: dict[str, Any]) -> dict[str, Any]:
    """Rename legacy keys (and their `measured` entries) in place so later code sees only new names.

    A non-null value under the new key wins; otherwise the legacy value moves over.
    """
    for old, new in LEGACY_MANUAL_KEYS.items():
        if old in data:
            value = data.pop(old)
            if data.get(new) is None:
                data[new] = value
    measured = data.get("measured")
    if measured:
        data["measured"] = [LEGACY_MANUAL_KEYS.get(m, m) for m in measured]
    return data


def restore_time_stats(durations_h: list[float], any_service_impacting: bool) -> tuple[float | None, float | None]:
    """(median, longest) time to restore in hours, rounded to 0.1.

    Both are 0.0 when there was no service-impacting incident (scored as Elite) and
    None when there were some but none has a restore duration yet.
    """
    if durations_h:
        return round(statistics.median(durations_h), 1), round(max(durations_h), 1)
    if any_service_impacting:
        return None, None
    return 0.0, 0.0

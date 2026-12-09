# EPI Scoring Design

This document records the rationale behind the EPI metric definitions, band thresholds, and scoring mechanics. It answers the recurring question: *"What does each band mean, and how are metric scores computed?"*

> **Apr 2026:** The composite EPI score (0–100, built from 13 metrics grouped into 4 components) was retired. The `score-epi` pipeline now returns per-metric results — each metric's value, band, and month-over-month change is reported individually. No single number collapses the nuance. The band thresholds and scoring mechanics below are unchanged.

> **Oct 2026:** MRs per engineer and features shipped are no longer banded. Volume is not productivity: a band such as "Elite" on a count turns it into a target, and counts rise with refactors, AI-generated code and small-commit habits regardless of outcomes. Both are still computed and reported under `score_product()["context_metrics"]` as unbanded context. Features shipped remains the denominator of post-release defect rate.

---

## Band thresholds

Bands map metric values to scores: **Elite (90–100)**, **Happy (70–89)**, **Acceptable (50–69)**, **Concerning (0–49)**.

| Metric | Concerning | Acceptable | Happy | Elite |
|---|---|---|---|---|
| Deployment frequency (releases/month) | < 1 | 1–4 | 4–8 | ≥ 8 |
| Change failure rate (%) | > 30% | 15–30% | 5–15% | < 5% |
| Post-release defect rate (%) | > 35% | 20–35% | 10–20% | < 10% |
| Lead time (days) | > 21 | 7–21 | 3–7 | < 3 |
| Time to restore, median (hours) | > 12h | 4–12h | 1–4h | < 1h |
| Bus factor | ≤ 1 | 2 | 3 | ≥ 4 |
| Knowledge distribution (%) | < 40% | 40–60% | 60–80% | ≥ 80% |

**Threshold sources:**
- **Deployment frequency, lead time, CFR, time to restore**: band names and thresholds are EPI's own, calibrated to monthly granularity and informed by DORA's published ranges (elite performers ship multiple times per day, so bands are compressed accordingly). They are not DORA's performance clusters; DORA 2025 replaced the elite/high/medium/low clusters with team archetypes.
- **Bus factor, knowledge distribution**: set from first principles. A bus factor of 1 is objectively a risk regardless of team size; Elite (≥ 4) represents a team where knowledge loss from any individual departure is manageable.

---

## Scoring mechanics

**Linear interpolation:** scores within a band are interpolated linearly between the band's min and max score. A metric at the midpoint of the Happy band scores ~79, not 70 or 89.

**Time to restore is a median.** Restore times are right-skewed: most incidents are fixed quickly and one is not. A mean lets that one incident decide the band; the median reports the typical restore, and the longest restore is shown beside it as unbanded context so the worst case stays visible. Illustration: restores of 0.5 / 0.8 / 1.2 / 1.5 / 20 hours give a mean of 4.8h (Acceptable), a median of 1.2h (Happy) and a longest restore of 20h (context). Since a median is never above the mean for right-skewed data, the change can only move a value into the same or a better band. The thresholds are unchanged; `examples/` holds no incident events, only pre-aggregated values, so they could not be re-calibrated against it. Files that still carry the legacy `mttr_hours` (a mean) are read as the median until re-collected.

**Missing data:** null metrics are excluded from the per-metric output dict. If a metric cannot be computed (no git data, no manual input), it simply does not appear in `score_product()["metrics"]`.

---

## Unbanded context metrics

These metrics are computed and charted with their trend, and reported under `score_product()["context_metrics"]`. They get no score, band or direction of change, so they cannot become targets.

**Cycle delivery accuracy is not banded.** A band on the share of committed items delivered rewards teams that commit to less. It is still computed and charted with its trend, under `context_metrics`; EPI collects no scope-change data, so it is shown on its own.

**Commit intentionality is not banded.** It comes from commit-message classification, and AI tools write tidy commit messages for free, so a band would reward message style, not work. It is still computed (per product and per repo) and charted with its trend, under `context_metrics`.

**Bug-fix share is not banded, and is no longer called rework rate.** The old `rework_rate` (bugfix commits / feature + bugfix commits) was a count of commits classified as bugfix, not DORA's deployment rework rate (unplanned deployments to fix a user-facing problem), which EPI does not measure. The metric is now `bugfix_share`, reported under `context_metrics`; its band is retired, so the "calibrated from 14 months of git data" line went with it. Files that still carry `rework_rate` are read as `bugfix_share`.

---

## Dashboard grouping

The dashboard charts each metric under one heading. Banded metrics carry band lines; context metrics carry a "context" badge and none.

| Heading | Banded | Context (unbanded) |
|---|---|---|
| Delivery (DORA) | Deployment frequency, Lead time, Change failure rate, Time to restore (median) | Longest restore |
| Quality | Post-release defect rate | — |
| Team Health | Bus factor, Knowledge distribution | — |
| Planning — context, not a target | — | Cycle delivery accuracy |
| Commit mix — context, not targets | — | Commit intentionality, Bug-fix share |
| Throughput — context, not targets | — | Commits per engineer (git-derived, not in `score-epi`), MRs per engineer, Features shipped |

---

## Revision history

| Date | Change | Reason |
|---|---|---|
| Feb 2026 | Initial 4-component model established | First board-facing EPI report |
| Mar 2026 | Added `commit_intentionality` to Delivery Velocity; rebalanced sub-weights | AI adoption is changing commit patterns; raw MR/commit volume is no longer sufficient as a velocity proxy |
| Apr 2026 | This document created | Recurring stakeholder questions about weight rationale |
| Apr 2026 | Composite EPI score retired; per-metric output only | Stakeholders wanted metric-level transparency instead of a single collapsed number |
| Oct 2026 | MRs per engineer and features shipped unbanded; moved to `context_metrics` | Volume is not productivity — banding a count makes it a target |
| Dec 2026 | DORA wording corrected: "aligned with DORA 2024 benchmarks" became "EPI's own bands, informed by DORA's published ranges" | DORA now has five metrics and no longer publishes performance clusters, so EPI's bands cannot claim to be DORA's |
| Dec 2026 | Composite-score leftovers removed: weight columns and Collaboration Quality rows (no code) from `metrics_reference.csv`, the confidence-weighting paragraph (it was never output), and the component-weight groupings | The docs described mechanics the code no longer has |
| Dec 2026 | `rework_rate` renamed `bugfix_share` and unbanded; moved to `context_metrics` | It is not DORA's rework rate, and a share of bugfix commits is not a quality score |
| Dec 2026 | Commit intentionality unbanded; moved to `context_metrics` | AI tools write tidy commit messages for free, so a band rewards message style |
| Dec 2026 | Cycle delivery accuracy unbanded; moved to `context_metrics` | A band on planning accuracy rewards committing to less |
| Dec 2026 | MTTR (mean) replaced by time to restore (median), `restore_time_median_hours`; longest restore added as unbanded `restore_time_max_hours` | A mean of skewed restore times is decided by one incident; thresholds unchanged |

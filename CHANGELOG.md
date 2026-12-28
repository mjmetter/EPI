# Changelog

Notable changes to EPI. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and versions follow [Semantic Versioning](https://semver.org/): a change that breaks existing
data files, configuration or command-line options needs a new major version.

## [Unreleased]

### Added

- Failed deployment recovery time (DORA): `record-dora-event incident --action opened` takes
  `--caused-by-deployment` and `--deployment-sha`, and `collect-dora-metrics` reports
  `failed_deployment_recovery_median_hours`, the median restore over deployment-caused
  sev1/sev2 incidents, as unbanded context. It is `null` when no incident in the month is
  flagged; GitLab incidents can't carry the flag. Thanks to @techkayacodes, EPI's first
  outside contributor (#15).

### Changed

- Code of conduct updated from Contributor Covenant 2.1 to 3.0.
- Dependabot waits 3 days after a release before proposing a version update.
- CI pins GitHub Actions to a commit SHA instead of a version tag; Dependabot keeps the SHA and its version comment up to date.

## [1.0.0] - 2026-12-10

First release.

### Metrics and scoring

- DORA delivery metrics from real events: deployments from GitLab's deployments API or
  `record-dora-event` in any CI pipeline, incidents from GitLab or a CSV/uptime import.
- Time to restore is the median over serious incidents (`restore_time_median_hours`), with
  the longest restore of the month as context. Files with the old `mttr_hours` still load.
- Only outcomes are banded: deployment frequency, lead time, change failure rate, time to
  restore, post-release defect rate, bus factor and knowledge distribution.
- Unbanded context: merge requests per engineer, features shipped, longest restore, cycle
  delivery accuracy, commit intentionality and bug-fix share (renamed from rework rate,
  which is a different DORA metric; files with `rework_rate` still load).
- No composite score; each metric stands on its own.
- Jira and Linear for cycle data.

### Dashboard

- Static HTML: an overview, a page per product and a page per repository, with 13-month
  trends. Opens with DORA; volume charts are in a context section.
- Named contributors are opt-in (`--show-contributors`), also in the chat context.
- Chat panel using an OpenAI-compatible endpoint; the README says what it sends.

### Project

- Runs on Python 3.9 and later (developed on 3.11; CI also tests 3.9 and 3.13).
- Contribution guide, code of conduct, security policy, issue and pull request templates,
  and Dependabot.

[Unreleased]: https://github.com/mjmetter/EPI/compare/v1.0.0...HEAD
[1.0.0]: https://github.com/mjmetter/EPI/releases/tag/v1.0.0

# EPI Data Pipeline

Engineering Productivity Index — DORA-aligned metrics collection, scoring, and reporting that helps engineering teams see how they deliver and where to improve.

> Extracted from internal work at Bloomreach and published with permission; pre-release history squashed for confidentiality.

The story behind it, what I learned and how to use it: [Measuring an AI rollout without counting lines of code](https://michaelmetternich.com/articles/measuring-an-ai-rollout/). The rollout it measured: [Rolling out AI coding tools to a big engineering org](https://michaelmetternich.com/articles/rolling-out-ai-coding-tools/).

## Recommended use

EPI is built for **team-level, per-metric improvement**, not for judging people.

- **Team-level:** every metric is a team or product aggregate. "Per engineer" metrics are team totals divided by headcount, a rate, not a personal score. Named per-person data stays off unless you pass `--show-contributors`.
- **Per-metric:** each metric is reported on its own with its band and trend. There is deliberately no composite score, because one number hides the trade-offs between speed, quality and sustainability.
- **For improvement:** use the trends to start conversations with the team about bottlenecks, not as targets. Metrics that become targets get gamed.
- **With people, not instead of them:** pair the dashboard with a short developer survey: system data shows what moved, people tell you why.

Don't use EPI for individual performance reviews. If your organisation has a works council or similar employee representation, involve them before rolling it out.

**Deliberately not measured:**

- **Individual working hours or out-of-hours activity.** Commit timestamps are personal data, in a small team even an aggregate points at individuals, and in many countries this kind of monitoring needs the works council's consent. If someone is working at all hours, a manager who asks how each person is doing will notice sooner than a chart. Background: [Nobody asked them to work more](https://michaelmetternich.com/articles/nobody-asked-them-to-work-more/).
- **AI tool usage per person.** See [AI Adoption](#ai-health-metrics-collect-repo-health): team-level rollout context only.

## Quick Start

```bash
make setup          # Create .venv, install all dependencies (one-time)
source .venv/bin/activate
make check          # Lint + typecheck + all tests (same as CI)
```

## Try it with the example dataset

The repo ships with a small **synthetic** dataset (products `alpha` / `beta` / `gamma`)
so you can render the dashboard without wiring up any real data source:

```bash
make setup && source .venv/bin/activate
generate-productivity-report --base-dir examples --output-dir reports
open reports/productivity.html
```

To run against your own data, copy `repos.yaml.example` → `repos.yaml`, populate
`products/`, and set the env vars from `.env.example` (see [Configuration](#configuration)).

## Productivity Dashboard

A standalone static dashboard for monthly engineering reviews with teams and leadership. It combines four of the five DORA metrics with per-metric bands (deployment frequency, lead time, change failure rate, time to restore), a YoY deep-dive, AI tool spend tracking, and team throughput trends as context.

```bash
generate-productivity-report

# With options
generate-productivity-report --output-dir public/
generate-productivity-report --products app_a app_b
generate-productivity-report --show-contributors     # opt in to named per-person commit counts on repo pages

# Output — three page types
reports/productivity.html                          # Overview: all products, 13 months
reports/productivity_{product}.html                # Product: one line per repo
reports/productivity_{product}_{repo}.html         # Repo: full history + activity breakdown
```

### DORA's five metrics, and what EPI measures

DORA now describes software delivery performance with five metrics in two groups:

| Group | DORA metric | EPI |
|-------|-------------|-----|
| Throughput | Change lead time | Yes: lead time, median commit-to-deployment (merge commits excluded) |
| Throughput | Deployment frequency | Yes |
| Throughput | Failed deployment recovery time | Yes: broader time to restore counts all sev1/sev2 incidents; `failed_deployment_recovery_median_hours` tracks incidents flagged `--caused-by-deployment` as unbanded context |
| Instability | Change failure rate | Yes: % of deployments that were a rollback or hotfix |
| Instability | Deployment rework rate | No. EPI's bug-fix share counts bugfix commits, which is not the same thing |

EPI's band names and thresholds (Elite, Happy, Acceptable, Concerning) are its own: they are calibrated to
monthly granularity and informed by DORA's published ranges, but they are not DORA's performance clusters,
which DORA 2025 replaced with team archetypes. Sources:
[DORA metrics history](https://dora.dev/guides/dora-metrics/history/) and
[the five DORA metrics](https://cd.foundation/blog/2025/10/16/dora-5-metrics/).

### Outcome metrics

These are the metrics EPI scores, each with its own band and trend:

| Metric | Definition |
|--------|-----------|
| Deployment Frequency | Successful production deployments per month (DORA) |
| Lead Time | Median time from commit to the deployment that shipped it (DORA) |
| Change Failure Rate | % of deployments that were a rollback or hotfix (DORA) |
| Time to Restore (median) | Median time to restore after a sev1/sev2 incident. Counts all sev1/sev2 incidents, broader than DORA's failed deployment recovery time |
| Post-Release Defect Rate | defects reported after release / features shipped |

Team health (bus factor, knowledge distribution) is scored the same way. See
[EPI Scoring](#epi-scoring-score-epi).

The longest restore of the month sits beside the median as unbanded context: a median
is not moved by one bad incident, so the worst case needs a place of its own.

### Planning: context, not a target

Cycle delivery accuracy (% of committed cycle items delivered) is shown with its trend but
has no band: a band rewards teams that commit to less. EPI collects no scope-change data,
so the number stands on its own and says nothing about whether the plan was a good one.

### Commit mix: context, not targets

Commit intentionality (% of commits classified as feature, bugfix or test) comes from
commit-message classification. AI tools write tidy commit messages for free, so a band
would reward message style, not work. It is charted with its trend and has no band.

| Metric | Definition |
|--------|-----------|
| Commit Intentionality | (feature + bugfix + test commits) / all commits |
| Bug-fix Share | bugfix commits / (feature + bugfix commits) |

Bug-fix share is commit-based. It is not DORA's deployment rework rate (unplanned
deployments to fix a user-facing problem), which EPI does not measure.

### Throughput: context, not targets

**Volume is not productivity.** These show capacity shifts (e.g. after a reorg or a
tooling change) and explain movements in the outcome metrics; they are never scored or
used as targets. Each is a team average: the team's monthly total divided by its active
headcount, never a per-person figure.

| Metric | Definition |
|--------|-----------|
| MRs per Engineer | MRs merged / headcount |
| Commits per Engineer | non-bot commits / headcount |
| Feature Commits per Engineer | feature-classified commits / headcount |
| Lines Changed per Engineer | (added + removed lines) / headcount |

**Features:**
- 13-month rolling window — always shows true year-over-year comparison
- Overview:
  - Product filter checkboxes toggle chart datasets live; YoY badge per chart
  - Engineering metrics section — opens with four of the five DORA metrics, then quality and team health, each with band indicators and month-over-month delta per product; planning, commit mix and throughput charts come last, unbanded, as context
  - YoY deep-dive section — delta tables, trendlines, and residual analysis across the full archive history (not limited to 13 months)
  - AI spend stacked bar chart — LiteLLM, Cursor, and OpenAI cost by month from `ai-spend.yaml`; dual-axis active-users overlay
- Product page: sortable repo table (commits / contributors / MRs / lines); support repos collapsed
- Repo page: per-metric line charts + commit classification breakdown + AI Readiness / AI Adoption sections (a named top-contributors card is added only with `--show-contributors`)
- **AI chat panel** on every page — with page-specific context (metric series, repo list, classification data) baked into the system prompt and sent to your LLM provider with every question; see [Chat panel API key and data](#ci) before deploying
- Archive data support — historical JSON files in `products/<product>/archive/<year>/` are included in YoY analysis automatically

## Entry Points

| Command | Module | Purpose |
|---------|--------|---------|
| `collect-git-metrics` | `epi.collectors.git_metrics` | Collects 9 git/GitLab metrics per repo → `products/<product>/YYYY-MM_<repo>.json` |
| `collect-repo-health` | `epi.collectors.repo_health` | Collects AI Readiness + AI Adoption metrics → `products/<product>/health-YYYY-MM_<repo>.json` |
| `collect-dora-metrics` | `epi.collectors.dora` | Measures deployment frequency, change failure rate, lead time and time to restore (median and longest) from deployment/incident events → `products/<product>/manual-YYYY-MM.yaml` |
| `record-dora-event` | `epi.collectors.dora` | Appends a deployment or incident event from CI/CD → `products/<product>/dora-events.jsonl` |
| `score-epi` | `epi.scoring` | Scoring engine — reads metrics JSON + manual YAML, applies band interpolation |
| `generate-productivity-report` | `epi.reports.productivity` | Productivity dashboard — team trends, drilldowns, chat |
| `import-incidents-csv` | `epi.importers.incidents` | Converts incident CSV exports into manual YAML input files |
| `import-uptime` | `epi.importers.uptime` | Converts uptime monitoring exports into manual YAML health fields |

All commands are installed by `pip install -e .` (run via `make setup`).

## Data Flow

```
repos.yaml ──→ collect-git-metrics ──→ products/<product>/YYYY-MM_<repo>.json ──────┐
repos.yaml ──→ collect-repo-health ──→ products/<product>/health-YYYY-MM_<repo>.json ┤
repos.yaml ──→ collect-dora-metrics ──→ products/<product>/manual-YYYY-MM.yaml ──────┤
import-incidents-csv / import-uptime ──→ products/<product>/manual-YYYY-MM.yaml ─────┤
                                                                                      ▼
                                                                                score-epi
                                                                                      │
ai-spend.yaml (manually maintained) ─────────────────────────────────────────────── ┤
                                                                                      ▼
                                                                 generate-productivity-report
                                                                                      │
                                                                                      ▼
                                                                 reports/productivity.html
                                                                 reports/productivity_*.html
```

## Directory Structure

```
engineering-productivity-index/
├── repos.yaml                         # All products + repos config (single source of truth)
├── manual-input-template.yaml         # Template for non-automatable EPI metrics
├── manual-health-template.yaml        # Template for AI readiness/adoption overrides
├── SCORING_DESIGN.md                  # Threshold rationale and scoring mechanics
├── epi/                               # Python package (pip install -e .)
│   ├── bot.py                         # is_bot(), BOT_EXACT, BOT_PATTERNS
│   ├── config.py                      # load_repos_config(), load_yaml_file()
│   ├── scoring.py                     # EPI scoring engine
│   ├── api/
│   │   ├── cursor.py                  # Cursor analytics API client
│   │   ├── litellm.py                 # LiteLLM spend API client
│   │   └── gitlab.py                  # GitLab REST helpers
│   ├── collectors/
│   │   ├── git_metrics.py             # collect-git-metrics logic
│   │   ├── repo_health.py             # collect-repo-health logic
│   │   └── dora.py                    # collect-dora-metrics / record-dora-event logic
│   ├── importers/
│   │   ├── incidents.py               # import-incidents-csv logic
│   │   └── uptime.py                  # import-uptime logic
│   └── reports/
│       └── productivity.py            # generate-productivity-report logic
├── products/
│   └── <product>/
│       ├── YYYY-MM_<repo>.json        # Git metrics (auto — scheduled CI)
│       ├── health-YYYY-MM_<repo>.json # AI readiness/adoption (auto — scheduled CI)
│       ├── dora-events.jsonl          # Deployment/incident events (record-dora-event)
│       └── manual-YYYY-MM.yaml        # Deployments, incidents, time to restore (measured or manager-provided)
└── reports/                           # Git-ignored; regenerated from products/
    ├── productivity.html
    ├── productivity_<product>.html
    └── productivity_<product>_<repo>.html
```

## Configuration

### repos.yaml

Single source of truth for all products and their repositories. Copy
[`repos.yaml.example`](repos.yaml.example) to `repos.yaml` and fill in your own products,
hosts, and repos:

```yaml
products:
  app_a:
    display_name: "App A"
    gitlab_instance: https://githost.example.com
    token_env: GITLAB_TOKEN          # env var holding the API token
    repos:
      - name: service-one
        project_id: "123"
        path: /path/to/local/clone
        branch: main
        ticket_prefix: APPA
```

Tokens and instance URLs are read from environment variables — see
[`.env.example`](.env.example) for the full list. Never commit real tokens.

Ticket-type lookup (used to sharpen commit classification into feature/bugfix) is
optional and supports either **Jira** (`jira_instance` + `jira_token_env`) or
**Linear** (`linear_token_env`) per product — see the `app_linear` example in
[`repos.yaml.example`](repos.yaml.example). Without either configured, classification
falls back to regex matching on the commit subject.

## Development

```bash
make setup        # Create .venv, install all deps including epi package (one-time)
make check        # lint + typecheck + test (run before every commit)
make test         # pytest only
make test-cov     # tests with coverage report
make format       # auto-fix formatting and import order
make typecheck    # mypy only
make clean        # remove caches and venv
```

**Python 3.11** target. Runtime dependencies: **PyYAML** and **Jinja2**. Dev tools (ruff, mypy, pytest) installed via `make setup`.

Run a single test file or test:
```bash
python3 -m pytest tests/test_scoring.py -v
python3 -m pytest tests/test_productivity_report.py::TestChatIntegration -v
```

## CI

- **GitHub Actions** ([`.github/workflows/ci.yml`](.github/workflows/ci.yml)): runs
  `make check` (ruff lint + mypy + pytest) on every push and pull request.
- **Metrics collection** is intended to run on a schedule in your own infrastructure
  (e.g. a cron job or CI runner) that calls `collect-git-metrics` + `collect-repo-health`
  across your products and commits the JSON output to `products/`. That pipeline is
  environment-specific and is not included here.
- **Chat panel API key and data**: the generated HTML contains the literal placeholder
  `__LLM_API_KEY__` (and `__LLM_API_ENDPOINT__` for the endpoint). If you deploy the
  reports and want the in-page chat to work, substitute these at deploy time with your
  own OpenAI-compatible LLM proxy endpoint and key — do not bake real secrets into the
  committed HTML. The key then sits in the page, so don't publish a report with a real key
  substituted where people outside the team can open it.
  With every question, the panel sends the current page's numbers (metric series, repo
  list, commit classification) to the configured LLM provider. Use an account whose
  terms keep that data out of model training. Contributor names are only included when
  you generate the reports with `--show-contributors`.

## Metrics Reference

### Git Metrics (`collect-git-metrics`)

Raw inputs. Counts such as commits, MRs and lines changed are context for reading the
outcome metrics, not measures of productivity in themselves.

| Metric | What It Measures |
|--------|-----------------|
| Commits | Total + per contributor (feeds bus factor; names appear in the dashboard only with `--show-contributors`) |
| MRs Merged | Via GitLab API |
| Unique Tickets | Issue-tracker refs (Jira, Linear, etc.) in commit messages |
| Lines Changed | Added / removed |
| Focus Score | % commits changing < 50 lines |
| Commit Classification | feature / bugfix / test / tooling / maintenance / docs |
| Bug-fix Share | bugfix / (feature + bugfix) commits; commit-based, not DORA's deployment rework rate (unplanned deployments to fix a user-facing problem), which EPI does not measure |
| Bus Factor | Min contributors covering 80% of commits (trailing 6mo) |
| Knowledge Distribution | % modules touched by >1 contributor (trailing 6mo) |

### AI Health Metrics (`collect-repo-health`)

**AI Readiness** — code hygiene signals that indicate a repo is AI-tool-friendly:

| Metric | What It Measures |
|--------|-----------------|
| Ticket Reference Rate | % commits linking to an issue-tracker ticket |
| Feature-Test Coupling | % feature commits paired with a test commit |
| Test-to-Code Ratio | Test files / source files |
| Commit Message Quality | % messages with a meaningful subject line |
| README / CLAUDE.md / CI / Skills | File existence checks |

**AI Adoption** — signals of actual AI tool usage:

| Metric | What It Measures |
|--------|-----------------|
| AI-Assisted Commits | % commits with Claude/Cursor co-authorship markers |
| Cursor Tab / Composer | Line attribution from Cursor analytics API |
| Co-authored MRs | MRs with AI co-author labels in GitLab |

AI Adoption is **rollout context, not a target**. It shows whether a rollout is landing; it says
nothing about whether teams deliver better. Don't rank teams on it or set goals for it, and consider
hiding it once the rollout is done: as soon as teams are judged on agent usage, an idle agent starts
to look like waste, and developers start keeping every agent busy instead of finishing work.
Background: [An idle agent is not waste](https://michaelmetternich.com/articles/an-idle-agent-is-not-waste/).

### DORA Metrics (`collect-dora-metrics`)

Measures four of the five DORA metrics from real events instead of monthly estimates, and
writes them into `products/<product>/manual-YYYY-MM.yaml` — the file `score-epi`
already reads. Fields it measured are listed under `measured:` (the dashboard then
stops marking those metrics as manual); every other field in the file is kept.

| Metric | How it is measured |
|--------|-------------------|
| Deployment Frequency | Successful deployments to the production environment in the month |
| Change Failure Rate | Deployments that were a rollback (redeploy of an older SHA, or flagged `--rollback`) or a hotfix (ref matches `hotfix_ref_pattern`), divided by deployments |
| Lead Time | Median time from each commit's author date to the deployment that first shipped it (merge commits excluded) |
| Time to Restore | Median (and longest) open → resolve time of sev1 + sev2 incidents opened in the month |
| Incidents | Incidents opened in the month, by severity |

Each product picks its event sources under `dora:` in `repos.yaml` (see
`repos.yaml.example`):

- **`gitlab`**: deployments from GitLab's Deployments API (environment `production`
  by default), lead time from the compare API, incidents from issues of type
  *incident* (severity from `severity::1` / `sev1` / `S1` / `P0` labels or the
  incident severity field).
- **`events`**: an append-only `products/<product>/dora-events.jsonl` written by
  `record-dora-event`, for teams that deploy outside GitLab environments or track
  incidents elsewhere. Lead time uses the local clone of each repo.

```bash
# In the deploy job of any CI/CD pipeline:
record-dora-event --product app_b deployment --repo service-one --sha "$CI_COMMIT_SHA" --ref "$CI_COMMIT_REF_NAME"
# From an incident tool webhook or by hand:
record-dora-event --product app_b incident --id INC-42 --action opened --severity sev1
record-dora-event --product app_b incident --id INC-42 --action resolved

# Monthly, before score-epi:
collect-dora-metrics --product app_a --month 2026-03 [--dry-run]
```

### EPI Scoring (`score-epi`)

Each metric scores 0–100 via band interpolation. No composite score — each metric is reported individually with its value, band, and month-over-month comparison. The 7 scored metrics cover delivery (deployment frequency, lead time), quality (change failure rate, post-release defect rate), and health (time to restore, bus factor, knowledge distribution).

Volume metrics (MRs per engineer, features shipped), commit intentionality (% of commits classified as feature, bugfix or test), bug-fix share, cycle delivery accuracy and the longest restore of the month are reported alongside as unbanded context: they get no score or band, so they can't become targets.

Band thresholds: **Elite** 90–100 · **Happy** 70–89 · **Acceptable** 50–69 · **Concerning** 0–49

See [SCORING_DESIGN.md](SCORING_DESIGN.md) for threshold rationale and scoring mechanics.

## License

Copyright © Michael Metternich. Licensed under the [MIT License](LICENSE) — free
to use, modify, and self-host, with attribution retained per the license terms.
Contributions are welcome: see [CONTRIBUTING.md](CONTRIBUTING.md). Report security
problems privately, as described in [SECURITY.md](SECURITY.md).

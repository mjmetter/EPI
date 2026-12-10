# Security policy

## Reporting a vulnerability

Please don't report security problems in a public issue. Use GitHub's private reporting
instead: on the repository's **Security** tab, choose **Report a vulnerability**
([direct link](https://github.com/mjmetter/EPI/security/advisories/new)). Only the
maintainer sees the report. If you can't use GitHub, email
[opensource@michaelmetternich.com](mailto:opensource@michaelmetternich.com) instead.

Include what you found, how to reproduce it, and what an attacker could do with it.

## What to expect

EPI is maintained by one person in their own time. You can expect a first reply within
two weeks, and a fix or a decision as soon after as the problem warrants. You'll be
credited in the advisory unless you'd rather not be.

## Supported versions

Only the latest release and `main` get security fixes.

## Scope

Things that are in scope include:

- secrets (GitLab, Jira, Linear, Cursor or LLM tokens) leaking into collected data,
  logs or the generated HTML
- the generated dashboard running untrusted content (for example through repository
  names, commit messages or issue titles)
- named, per-person data appearing in reports or the chat context without
  `--show-contributors`

Out of scope: a real API key you substituted into a report yourself and then published.
The README explains why not to do that.

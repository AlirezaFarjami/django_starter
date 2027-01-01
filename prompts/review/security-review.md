# Review security controls

```text
Scope: [app, feature, diff or repository]

Review local source, settings and tests. Use existing static checks only.
Do not install packages, probe services, run exploits, edit code or commit.

Trace sensitive requests through permissions, storage, responses and logs.
Check ownership and staff access. Distinguish admin sessions from API cookies.
Consider input handling, uploads, CORS, CSRF, secrets, dependencies and
differences between development and production.

Verify concerns against callers, middleware and tests. Separate confirmed
gaps from deployment questions. Rank findings by severity and group by cause.
Include file and line, conditions, impact, fix and regression test. Omit
credentials, tokens and personal data.

Write only security-report.md at the repo root. If it exists, report in chat
instead. Summarize the top risk, checks performed and coverage limits.
```

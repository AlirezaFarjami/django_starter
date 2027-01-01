# Implement and verify a feature · Chat 2

Start a fresh chat after reviewing the [spec and plan](plan-feature.md). Use the same slug in both prompts.

If you want to run implementation, review, tests and integration separately, start with the [large-feature handoff](large-feature.md#handoff).

```text
Feature slug: [same slug as Chat 1]
Review mode: [step-by-step or continuous]

Read AGENTS.md, CLAUDE.md and these files under docs/features/<slug>/:
feature_spec.md and implementation_plan.md. Check them against the current
code. If either document is missing or the code contradicts the approved
behavior, explain the gap. Summarize the handoff and wait for "begin".

After "begin", implement the approved plan in order. In step-by-step mode,
pause after each step for my review. In continuous mode, keep going unless
a blocker would change the agreed behavior. For each step, record decisions
and mark its checkbox only after checking the result. Preserve unrelated work.

Use existing auth, services and selectors. For a new app, register settings,
v1 routes where relevant, and pytest discovery. Generate needed migrations
with Django. Check ownership, atomic writes and failure handling where relevant.

Write pytest cases from the spec. Map tests to rule IDs, including negative
cases. Use the test database and fake external providers. Review the full diff
for regressions and fix issues introduced by this change.

Run uv run python -m pytest and uv run python manage.py check.
For model changes run uv run python manage.py makemigrations --check --dry-run.
For API changes run uv run python manage.py spectacular --validate --fail-on-warn.

Write integration_check.md beside the plan. Report rule and scenario coverage,
checks and actual results, effects on existing consumers, data, configuration
and dependencies, and gaps with next actions. Conclude READY, MERGE WITH CAUTION
or NEEDS WORK and explain why. Do not commit, deploy or change live data.
```

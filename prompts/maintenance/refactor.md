# Refactor one step at a time

```text
Target: [module or workflow]
Problem: [what makes it hard to understand or change]

Read AGENTS.md, CLAUDE.md and the callers. Run affected tests to establish
a baseline. Propose tests for uncovered behavior first.

Rank changes by benefit. For each, name the problem, affected files and
verification method. Recommend leaving the code alone if appropriate.
Wait for my approval.

Apply one approved change at a time. Preserve API contracts, permissions,
side effects and test coverage. Report unrelated bugs separately.
After each change, run focused checks, explain the result and wait for
confirmation before continuing.

Finish with uv run python -m pytest. For API changes run
uv run python manage.py spectacular --validate --fail-on-warn.
Leave changes uncommitted.
```

Missing coverage? Start with [tests for existing code](../testing/existing-feature.md).

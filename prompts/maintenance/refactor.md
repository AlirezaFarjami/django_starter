# Refactor one step at a time

```text
Target: [Django module, workflow or specific files]
Friction: [what makes the code hard to understand or change]

Read AGENTS.md, CLAUDE.md and the relevant callers and tests. Establish a
baseline by running the affected tests. Identify the externally observable
behavior, including API shapes, errors, permissions, cookies and data writes
where applicable. If coverage is missing, propose characterization tests first.

Give me a ranked plan. For each item name the problem, proposed change,
files affected, benefit and how to verify it. Include what you ruled out and
why. Consider moving repeated queries into selectors or business rules out of
views only where the existing code benefits. Recommend no change if appropriate.

Wait for my approval. Then apply only the first approved item. Preserve existing
contracts and coverage. Avoid speculative abstractions, broad renames, new
features and unrelated bug fixes. Report bugs separately.

Run the relevant checks after each change. Tell me what moved, why, how you
verified behavior and what I should check manually. Wait for confirmation
before the next item. Finish with uv run python -m pytest and, if API code
changed, uv run python manage.py spectacular --validate --fail-on-warn.
Leave changes uncommitted.
```

If the baseline is missing, start with [tests for existing code](../testing/existing-feature.md).

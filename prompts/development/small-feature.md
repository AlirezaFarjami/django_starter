# Small feature

Example request: Show an empty state when a staff search returns no users.

```text
Change: [who needs what, and what must stay the same]

Read AGENTS.md, CLAUDE.md, the affected code and nearby tests. Propose the
smallest change, files involved, one success case and one edge case. Flag any
migration, new dependency or breaking API change. Wait for my approval.

Add a regression test, confirm it catches the gap, then implement the change.
Preserve unrelated edits. Run the affected tests and uv run python -m pytest.
For API changes run uv run python manage.py spectacular --validate --fail-on-warn.
Report results and remaining gaps. Leave changes uncommitted.
```

For changes across multiple workflows, use the [large feature guide](large-feature.md).

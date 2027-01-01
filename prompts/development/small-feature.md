# Ship a small change in one chat

Use this for a focused change with a clear outcome. Example: show an empty state when the staff user search returns no matches.

```text
Change requested: [what should change, for whom, and what should stay the same]

Read AGENTS.md, CLAUDE.md, the affected code and its nearest tests. Ask only
questions that would change the implementation. If the work needs a migration,
a new dependency or a breaking API change, explain why and suggest switching
to prompts/development/plan-feature.md before editing.

In chat, give me a short spec with the expected outcome, one success case
and one edge case. List the files and steps needed. Wait for my approval.

Once approved, add a focused regression test and confirm it catches the gap.
Make the smallest change that satisfies the spec. Reuse existing views,
services, selectors and fixtures where they fit. Keep unrelated edits intact.

Review the diff against both cases. Run the affected tests, then
uv run python -m pytest. If the API changed, also run
uv run python manage.py spectacular --validate --fail-on-warn.
Summarize the change, checks, assumptions and any remaining gaps. Leave it
uncommitted.
```

For a new app or a change that spans several workflows, use [feature planning](plan-feature.md).

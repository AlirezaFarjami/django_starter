# Review and update dependencies

```text
Scope: [package, runtime, image or full repository]
Mode: [report only or apply compatible updates]

Read AGENTS.md and CLAUDE.md. Default to report only. Inventory relevant
direct and transitive dependencies in pyproject.toml and uv.lock, the Python
version, Dockerfile stages and Compose images. Check official release notes,
support timelines and advisories against pinned versions, actual usage,
runtime constraints and stored data. Cite primary sources. If evidence is
unavailable, label it unknown and skip unverified upgrades.

Lead with unresolved risks. Recommend compatible stable upgrades. Separate
breaking changes and data migrations, especially database image upgrades.
If a fix requires one, give the advisory, impact and migration priority.

In report mode, stop here without changing files. In apply mode, establish
a baseline in an isolated checkout. Apply compatible updates in small batches
with uv, using targeted upgrades where possible. Regenerate requirements.txt
with make requirements after lock changes. Inspect the diff for unrelated
churn. Preserve existing work. Do not commit, deploy or touch live data.

For each batch compare uv run python -m pytest, Django checks, builds and
relevant smoke tests against baseline. For API changes validate with
uv run python manage.py spectacular --validate --fail-on-warn. Keep only
verified batches. Undo only your own failed batch in isolation.

Report versions before and after, verified results, skipped items, support
end dates or unknowns, upgrade deadlines and remaining risks.
```

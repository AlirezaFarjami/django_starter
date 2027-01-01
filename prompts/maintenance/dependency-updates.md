# Review and update dependencies

```text
Scope: [package, runtime, image or repository]
Mode: [report only (default) or apply compatible updates]

Read AGENTS.md and CLAUDE.md. Check relevant direct and transitive versions
in pyproject.toml, uv.lock, Python, Dockerfile and Compose against official
advisories, release notes and support dates. Cite sources. Assess actual
usage and data compatibility. Flag breaking fixes and migration deadlines.

In report mode, leave files untouched. In apply mode, baseline an isolated
checkout. Update verified compatible releases in small batches. Use targeted
uv upgrades and run make requirements after lock changes.

Compare each batch with baseline using uv run python -m pytest, Django checks,
builds and relevant smoke tests. For API changes run
uv run python manage.py spectacular --validate --fail-on-warn.
Undo only your own unverified changes. Do not commit, deploy or touch live data.

Lead with unresolved risks. Report version changes, skips, support end dates
or unknowns, and check results.
```

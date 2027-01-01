# Test an existing feature without a spec

```text
Target: [feature, endpoint or module]

Read the docs, callers, implementation and tests. List the rules and proposed
cases. Separate documented requirements, observed behavior and suspected bugs.
Wait for my approval before editing tests.

Follow CLAUDE.md and docs/automated-testing.md. Edit only test files. Reuse
fixtures, use pytest-django's test database and fake external calls. Test one
behavior per case. Cover relevant boundaries, permissions and failures.
For APIs, check response shape, status and persisted changes.

Run the new cases and uv run python -m pytest. Map rules to test results.
Report failures, assumptions and gaps. Keep expectations intact.
```

Next, [refactor in small steps](../maintenance/refactor.md).

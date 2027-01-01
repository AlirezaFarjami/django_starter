# Test an existing feature without a spec

Use before a refactor or when taking over untested code.

```text
Target: [feature, endpoint or module]

Read AGENTS.md, CLAUDE.md, docs/automated-testing.md, related callers, docs,
tests and implementation. Infer the intended contract. Separate documented
rules from observed behavior and possible bugs. Give each rule a number and
outline Given/When/Then cases, assumptions and ambiguities. Explain which
cases need unit tests and which require Django integration tests. Wait for
my corrections or approval before writing tests.

After approval, edit only test files. Reuse fixtures in the relevant app.
Test one behavior per case. Use test_<subject>__when_<context>__then_<outcome>
and include the verb for HTTP tests. Parametrize similar cases with readable
IDs. Verify pytest discovers the new tests.

Exercise public behavior. Use pytest-django's test database for persistence,
and fake external calls. Cover relevant boundaries, invalid input, permissions,
provider errors and side effects. For API tests check response shape and state
changes as well as status. Avoid assertions that only mirror private helpers.

Run the new cases and uv run python -m pytest. Map each rule to its tests and
results. Flag failures, untested rules and assumptions that need confirmation.
Don't change product behavior or weaken assertions to get a green run.
```

Next, [refactor in small steps](../maintenance/refactor.md).

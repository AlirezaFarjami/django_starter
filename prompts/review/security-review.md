# Review security controls

```text
Scope: [app, feature, diff or whole repository]

Perform a read-only defensive review of the local source. Read AGENTS.md,
CLAUDE.md, relevant settings and tests. Use existing local static checks
where suitable. Do not install packages, probe services, run exploits, edit
code, change settings or commit. The only output file is security-report.md
at the repository root. If it already exists, return the report in chat.

Start with the most sensitive workflows in scope. Trace what users can
request, which server-side checks apply, and what data reaches storage,
responses, templates and logs. Check ownership and role enforcement, including
staff-only pages. Distinguish admin sessions from API cookies. Review relevant
authentication, input handling, CORS, CSRF, secret handling, file processing
and dependency configuration. Compare development and production settings.

Verify each concern against callers, middleware, framework behavior and tests.
Separate confirmed control gaps from items requiring deployment evidence.
Never copy credentials, tokens or personal data. Group repeated issues by
root cause. Rank confirmed findings by severity. Give file and line references,
conditions, impact, a defensive fix and a regression test recommendation.

Close with checks performed and coverage gaps. In chat summarize the counts,
highest priority item, main limitation and report location. If you found
nothing, state the scope and limits of the review.
```

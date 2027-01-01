# Large features in two chats

Choose **one** mode. Both use `docs/features/<slug>/` to pass the spec and plan to a fresh chat in the same checkout. For example, use `note-sharing` for a feature that lets note owners create and revoke read-only links.

- [Quick](#quick) · One prompt per chat. Approve the design, then let the assistant implement, review and test.
- [Step by step](#step-by-step) · Send each of the seven prompts separately to review intermediate results.

## Quick

### Chat 1 · Plan

```text
Feature slug: [short-kebab-case-name]
Story: [who needs what, why, constraints and exclusions]

Read AGENTS.md, CLAUDE.md, relevant code and tests. Resolve blockers with me.
Edit only these two files under docs/features/<slug>/. Preserve prior decisions.

Write feature_spec.md with inputs, outputs, permissions, numbered rules and
Given/When/Then scenarios for success, denial and failure. Propose a Django
design covering data, migrations and external calls. Wait for my approval.

Then write implementation_plan.md with decisions, dependencies, rollout risks
and a checklist mapping each step to rule IDs, files and verification.
Return both paths and open questions. Leave changes uncommitted.
```

### Chat 2 · Implement and verify

Review the two files, then send this prompt in a new chat. Reply `begin` when the summary matches your plan.

```text
Feature slug: [same slug as Chat 1]

Read AGENTS.md, CLAUDE.md and the files feature_spec.md and implementation_plan.md
under docs/features/<slug>/. Summarize the plan and flag missing files or
conflicts. Wait until blockers are resolved and I say "begin".

Then complete the checklist in order, verifying each item before marking it
done. Preserve unrelated work. Review the diff, fix in-scope regressions and
map pytest cases to the spec, including failure paths. Fake external calls.

Run uv run python -m pytest and uv run python manage.py check.
For model changes run uv run python manage.py makemigrations --check --dry-run.
For API changes run uv run python manage.py spectacular --validate --fail-on-warn.

Write integration_check.md beside the plan with results, gaps, risks to data
and consumers, actions and a verdict (READY, MERGE WITH CAUTION or NEEDS WORK).
Do not commit, deploy or change live data.
```

## Step by step

Use steps 1–3 in Chat 1. Start Chat 2 with the [handoff](#handoff), then send steps 4–7 one at a time.

### 1. Clarify requirements

For the note-sharing example, choose `DB-BACKED`.

```text
Feature slug: [short-kebab-case-name]
Service types: [DB-BACKED, INTELLIGENT, AUTOMATION or a combination]
Story: [who needs what, why, constraints and exclusions]

Read AGENTS.md, CLAUDE.md, relevant code, tests and docs. Ask only unanswered
questions that could change behavior, design or failure handling. Rank them
by impact. If nothing blocks progress, say so. Leave files untouched.
```

### 2. Write the spec

Answer the questions first. For example, decide what a previous reader should see after the owner revokes a link.

```text
Use our answers to write only docs/features/<slug>/feature_spec.md.
Record the service types, users, inputs, outputs, access rules, observable
effects and exclusions. Preserve existing decisions and flag conflicts.

Number rules (R1, R2) and link them to Given/When/Then scenarios (S1, S2).
Cover success, denial, boundaries and failures. Keep design choices for
the plan. Resolve open questions with me before moving on.
```

### 3. Design and plan

```text
Design mode: [review or autonomous]

Read the spec and trace affected Django apps and consumers. Explain tradeoffs
for the relevant service types.
- DB-BACKED: ownership, migrations, transactions, concurrency and query costs.
- INTELLIGENT: LLM inputs, invalid output, timeouts and fallback behavior.
- AUTOMATION: interrupted runs, retries, duplicate effects and cleanup.

In review mode, present the design and wait for approval. In autonomous mode,
choose the approach and proceed. Write only implementation_plan.md beside
the spec. Include decisions, dependencies, rollout and rollback needs, and
an ordered checklist linking each step to rule IDs, files and a verification
method. Return both document paths and any blockers.
```

### Handoff

Review both files. Open Chat 2 and send this block first. Step 4 includes the `begin` signal.

```text
Feature slug: [same slug as Chat 1]

Read AGENTS.md, CLAUDE.md and both files in docs/features/<slug>/:
feature_spec.md and implementation_plan.md. Check them against the code.
Summarize the expected behavior, biggest risk and first unfinished step.
Flag missing files or conflicts. Wait until blockers are resolved and I send
"begin". Preserve unrelated work. Do not commit, deploy or change live data.
```

### 4. Implement

```text
begin

Implement the approved checklist in order. Pause after each verified item
for my confirmation before starting the next one.
Follow repository conventions. Ask before destructive operations or changes
to agreed behavior. Verify each item before checking it off in the plan.
Record assumptions and leave blocked items unchecked. Summarize changes
and results, then wait for review.
```

### 5. Review the implementation

```text
Compare the diff with the spec and existing callers. Trace permissions,
side effects and error handling across the selected service types.
Fix in-scope regressions and rerun affected checks. Flag security-sensitive
decisions for my review. Record evidence, fixes and remaining issues in
implementation_plan.md. Stop here.
```

### 6. Test the spec

```text
Map each rule and scenario to existing pytest cases. Add missing tests for
observable outcomes and failures. Follow docs/automated-testing.md. Use the
test database and fake external providers.

Run the affected tests and uv run python -m pytest. Record test names,
results, rule and scenario coverage (X/Y), and gaps in implementation_plan.md.
Report failures without weakening expectations. Stop here.
```

### 7. Check integration and readiness

```text
Compare the spec, updated plan and diff. Check existing callers, shared code,
data, configuration and dependencies. Rerun stale tests and run these checks:
- uv run python manage.py check
- Model changes: uv run python manage.py makemigrations --check --dry-run
- API changes: uv run python manage.py spectacular --validate --fail-on-warn

Write only integration_check.md beside the plan. Report check outcomes,
coverage gaps, affected consumers, risks and actions. Explain your verdict
(READY, MERGE WITH CAUTION or NEEDS WORK). Failed checks or unresolved
blockers rule out READY.
```

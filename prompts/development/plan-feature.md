# Plan a feature · Chat 1

Use for a new app or a change involving data, permissions or multiple endpoints. Reuse the same slug in [Chat 2](build-feature.md).

For separate prompts at each stage or autonomous design, use the [seven-step guide](large-feature.md#english).

```text
Feature slug: [short-kebab-case-name]
User story and constraints: [who needs what, why, and what is out of scope]

Read AGENTS.md, CLAUDE.md and the relevant code and tests. Find the closest
existing workflow. Work on the design only. Keep the two documents below in
docs/features/<slug>/, replacing <slug> with my feature slug. Preserve any
existing decisions and flag conflicts.

1. Before writing, ask a numbered list of only the unanswered questions that
   affect behavior, ownership, failure recovery or compatibility. Put the most
   consequential first. Wait for answers if there are blockers.

2. Write feature_spec.md. Describe the user outcome, inputs, outputs, access
   rules, and exclusions. Give each rule a stable ID. Include concrete
   Given/When/Then scenarios for normal use, failures and meaningful boundaries.
   Mark open questions. Keep database and implementation choices for the plan.

3. Propose a design and wait for my review. Cover the relevant Django apps,
   request path, persistence, migrations, transactions, query costs and external
   calls. Explain meaningful tradeoffs. For model integrations include invalid
   output and timeouts. For automation cover interruption and retries.

4. After approval write implementation_plan.md. Include a short architecture
   summary, checkboxes with file paths and verification steps, dependencies,
   assumptions, and any rollout or rollback constraints. Map each step to
   rule IDs. A new session must be able to work from these files alone.

End with both paths and any unresolved decisions. Do not edit application code,
stage files or commit.
```

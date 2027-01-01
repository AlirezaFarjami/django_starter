# Get a second opinion on a change

```text
Task and intended outcome: [original request]
Changes to review: [working tree, commit or branch diff]

Prepare a concise handoff for a reviewer who has access to the same checkout.
Read the diff, relevant tests, callers and repository guidance. State the
expected behavior, summarize what changed, and list assumptions, tradeoffs,
checks actually run and gaps. Identify the smallest set of files or hunks
needed to verify the change, including unchanged code that defines contracts.

End with a short, self-contained prompt I can paste into a fresh chat.
Include the exact scope and expected outcome. Ask the reviewer to independently
check correctness, assumptions, regressions and missing tests against the
source. Request findings ordered by impact with file and line references,
and a clear distinction between observed problems and open questions.

Keep the handoff in chat. Do not include secrets, personal data, logs or
environment contents. Do not modify, archive, upload or send any files.
```

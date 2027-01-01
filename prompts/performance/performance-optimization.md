# Optimize one finding

```text
Finding: [assigned ID or highest-priority eligible finding]

Read performance-report.md and any performance-results.md and
performance-verification.md at the repository root. Preserve the original report, benchmarks
and unrelated work. Use isolated local data and fake external calls.
Do not commit, deploy or access production.

Check prerequisites and prior results. Retry only on request or new evidence.
Reproduce one confirmed bottleneck before editing. Record baseline variation and
acceptance criteria. If already resolved or unreproducible, log why and stop.

Make the simplest fix preserving contracts, permissions, transactions and
side effects. Seek approval for new dependencies, infrastructure or risky
migrations. Add regression coverage and run the checks in AGENTS.md.

Repeat matched trials. Compare completed work, latency, throughput, errors,
CPU, RAM and downstream costs. Unless checks pass and meaningful gains
exceed variation and justify complexity, undo only your edits.

Append the ID, workload, revisions, files, commands, before/after measurements
with units and variation, tests, tradeoffs and rationale to performance-results.md.
Record implemented, resolved indirectly, reverted, blocked or skipped.
Omit sensitive data. Stop after one finding.
```

Next, [verify integrated changes](performance-verification.md).

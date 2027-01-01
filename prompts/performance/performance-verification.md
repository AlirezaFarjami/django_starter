# Verify performance independently

```text
Read performance-report.md and performance-results.md at the repository root.
Check the integrated diff against recorded outcomes. Use existing tools and
isolated local data. No installs, external calls, deployments or production access.

Rerun original and neighboring workloads under matched conditions, including
scaling checks. Rerun the original revision separately when practical. Compare
directly. Never sum speedups.

Test equivalent outputs, permissions, side effects and completed work. Check
acceptance criteria, latency, successful throughput, errors, CPU per success,
sustained utilization, RAM across cycles and downstream costs.

Write only performance-verification.md at the repository root. Lead with
regressions. Tabulate before/after results by workload with revisions, commands,
units, variation, setup differences and test results. Rate each implemented
or indirectly resolved ID pass, fail or inconclusive with evidence. Mark
unreliable comparisons inconclusive. List gaps and next actions. Omit
sensitive data. Link the report and stop.
```

[Review](performance-review.md) · [Optimize](performance-optimization.md)

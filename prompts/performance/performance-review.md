# Performance review

```text
Scope: [workflow, endpoint, job, command or application]

Use existing tools and isolated local data. No installs, external calls,
production access, deployments or commits. Leave code and settings unchanged.
Reuse benchmarks or add isolated benchmarks and fixtures under performance/benchmarks/.

Prioritize critical, frequent or costly workloads. Define success, side effects
and timing through actual completion. Repeat bounded trials, varying one factor
at a time. Profile separately to confirm causes.

Record revision, local changes, environment, limits, workers, commands,
fixtures, resets, cache state, warm-up, concurrency, duration and sample count.
Report units and variation for median latency, p95 where supported, successful
throughput, errors, CPU per success, sustained utilization and RAM across cycles.

Write performance-report.md at the repository root. Start with a baseline table
linking every measured workload to reproduction steps. Preserve previous IDs,
measurements and benchmark inputs. Never overwrite an active baseline.
Rank confirmed causes by impact and usage. Assign stable IDs like PERF-001.
For each, cite code locations, workloads, evidence, a simple fix,
dependencies and measurable acceptance checks covering correctness, budgets
and normal variation.

Separate hypotheses, assumptions and gaps. Omit sensitive data. Zero findings
is a valid outcome. Link the report and stop before implementation.
```

Next, [optimize one finding](performance-optimization.md).

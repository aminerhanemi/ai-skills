# Fitness functions

A **fitness function** is any automated mechanism that objectively checks that an architecture characteristic (or a combination) still holds. It is not a framework: it is a new use of tools teams already have: tests, metrics, monitors, chaos experiments. Think of them as a checklist the build runs for you, so important-but-not-urgent qualities don't erode under deadline pressure.

## Kinds

| Kind | When it runs | Good for |
|---|---|---|
| Architecture / dependency test | Every build | Layer rules, module boundaries, no cycles, "domain doesn't import framework" |
| Metric threshold in CI | Every build | Complexity, module size, coupling, bundle/payload size |
| Performance / load test | Nightly or pre-release | Latency percentiles, throughput, elasticity under bursts |
| Production monitor / alert | Continuously | Availability, error rates, latency SLOs, cost |
| Chaos experiment | Scheduled or on demand | Fault tolerance, recoverability |
| Conformance scan | Build and/or production | Security config, dependency vulnerabilities, required endpoints (health checks), orphaned resources |

## Examples by characteristic

| Characteristic | Fitness function idea |
|---|---|
| Modularity | Fail the build if module dependency cycles appear; enforce allowed dependency directions between modules/layers |
| Maintainability | Fail if any function exceeds a cyclomatic complexity threshold (industry often uses 10; aim lower, ~5, unless the domain is truly algorithmic) |
| Testability | Coverage threshold **plus** mutation testing on core modules, since coverage alone can be gamed by weak assertions |
| Deployability | Track deploy frequency, duration and failure rate; alert on regressions |
| Performance | p95/p99 latency budget per critical endpoint in a load test; front-end budgets (first render, bytes per page) |
| Scalability | Load test at target concurrency: latency stays within budget |
| Elasticity | Burst test (e.g. 10× load in 60s): error rate stays below X%, scale-out completes within Y s |
| Availability | Uptime/SLO monitor with error budget alerts |
| Fault tolerance | Chaos test: kill an instance or add latency to a dependency; the critical path keeps working |
| Recoverability | Scheduled restore-from-backup drill within RTO; kill a batch job mid-run and verify it resumes |
| Security | Dependency vulnerability scan, static analysis rules, "no secrets in code" scan, config conformance checks |
| Interoperability | Contract tests for published APIs; backward-compatibility check on schema changes |

## Tools by ecosystem (non-exhaustive; verify current status before adopting)

| Need | Options |
|---|---|
| Architecture/dependency rules | Java/Kotlin: ArchUnit, Konsist (Kotlin) · .NET: NetArchTest, ArchUnitNET · JS/TS: dependency-cruiser, eslint-plugin-boundaries · Python: import-linter · PHP: Deptrac · Go: go-arch-lint |
| Complexity (multi-language) | lizard, SonarQube, language linters with complexity rules |
| Load / performance | k6, Gatling, JMeter, Locust; Lighthouse CI for web page budgets |
| Chaos | Chaos Mesh, LitmusChaos, Toxiproxy, cloud fault-injection services |
| Security | Semgrep, CodeQL, Trivy, OWASP ZAP, dependency scanners |
| Contracts | Pact, schema registries with compatibility checks, OpenAPI diff tools |

When the project's stack has no dedicated tool, a fitness function can be a short script in the test suite (parse imports, count files, call an endpoint) that fails with a clear message.

## Language-agnostic shape of a dependency rule

```
rule "domain must not depend on infrastructure":
  for each file in modules/domain/**:
    for each import in file:
      assert import does not start with "modules/infrastructure"
  on failure: print file, import, and a link to the ADR that explains why
```

## Rules for introducing them
1. Start with the top-3 characteristics; one good check each beats many noisy ones.
2. Explain the purpose to the team (and link the ADR) before the check can fail a build.
3. Make failure messages actionable: what broke, why the rule exists, how to fix it.
4. Thresholds are project-specific; start at the current value and ratchet toward the target instead of failing everything on day one.

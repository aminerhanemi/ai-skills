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
| Responsiveness (client apps) | Frame-rate run of the heaviest screen on a low-end target device; fail on dropped-frame bursts or a score below the agreed level |
| Resource efficiency | Peak-memory run with the largest realistic content (e.g. 10 tracks × 3 min); app size budget in CI |
| On-device data durability | Test that kills the write midway and checks the previous file is intact; end-to-end test that backgrounds or interrupts the app mid-task and checks nothing is lost |
| Timing accuracy | On-device loopback test: play a reference signal, capture it, measure the offset; fail above the tolerance. Store the result per device or route |
| Platform portability | The same end-to-end suite on every target platform |
| Localization | Test that fails when any language misses a key or has an empty string |
| Privacy / offline | Lint rule or test that fails on network calls (`fetch`, HTTP clients) outside an allowed module |

## Tools by ecosystem (non-exhaustive; verify current status before adopting)

| Need | Options |
|---|---|
| Architecture/dependency rules | Java/Kotlin: ArchUnit, Konsist (Kotlin) · .NET: NetArchTest, ArchUnitNET · JS/TS: ESLint's built-in `no-restricted-imports` (no new dependency), dependency-cruiser, eslint-plugin-boundaries · Python: import-linter · PHP: Deptrac · Go: go-arch-lint |
| Complexity (multi-language) | lizard, SonarQube, language linters with complexity rules |
| Load / performance | k6, Gatling, JMeter, Locust; Lighthouse CI for web page budgets |
| Chaos | Chaos Mesh, LitmusChaos, Toxiproxy, cloud fault-injection services |
| Security | Semgrep, CodeQL, Trivy, OWASP ZAP, dependency scanners |
| Contracts | Pact, schema registries with compatibility checks, OpenAPI diff tools |
| Mobile end-to-end | Maestro, Detox, Appium, XCUITest, Espresso |
| Mobile performance | Flashlight (React Native, Android), Android Macrobenchmark and JankStats, Xcode Instruments and XCTest performance metrics, Perfetto |
| Web front-end | Lighthouse CI, bundle-size checks (size-limit), Playwright traces |

When the project's stack has no dedicated tool, a fitness function can be a short script in the test suite (parse imports, count files, call an endpoint) that fails with a clear message.

## Language-agnostic shape of a dependency rule

```
rule "domain must not depend on infrastructure":
  for each file in modules/domain/**:
    for each import in file:
      assert import does not start with "modules/infrastructure"
  on failure: print file, import, and a link to the ADR that explains why
```

## Example: layer rule in JS/TS with no new dependency

```js
// eslint.config.js: screens and components may not reach into audio, storage or export
{
  files: ['src/app/**', 'src/components/**'],
  rules: {
    'no-restricted-imports': ['error', {
      patterns: [{
        group: ['@/audio/*', '@/storage/*', '@/export/*'],
        message: 'Screens call store actions; see docs/architecture (layer rule).',
      }],
    }],
  },
}
```

To still allow type-only imports, use the same options with `@typescript-eslint/no-restricted-imports` and `allowTypeImports: true`.

## Measurement checks that need a device
Some characteristics (timing, frame rate, memory, battery) can only be measured on real hardware. When CI cannot run them:
1. Build the check anyway, as a developer screen or an end-to-end flow that prints a pass/fail number.
2. Run it at fixed checkpoints (before each release, after changes to the hot path) and record the result in the repo.
3. Mark the characteristic *Unverified* until the first real result exists.

## Rules for introducing them
1. Start with the top-3 characteristics; one good check each beats many noisy ones.
2. Explain the purpose to the team (and link the ADR) before the check can fail a build.
3. Make failure messages actionable: what broke, why the rule exists, how to fix it.
4. Thresholds are project-specific; start at the current value and ratchet toward the target instead of failing everything on day one.

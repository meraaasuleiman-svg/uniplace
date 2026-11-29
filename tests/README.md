# Automated tests

## Prerequisites

Clone the team repository and check out the branch/commit being reviewed. Use JDK 17 (or 21) with `JAVA_HOME` set to that JDK, Git and Python 3.10 or later. First Maven execution needs network access. No Python packages or AI key are needed for Applications tests. Use fictional fixtures only.

Run commands below from the repository root unless a command explicitly changes folder. Windows users can substitute `python` for `python3` and `mvnw.cmd` for `bash ./mvnw`. Tests create isolated H2 databases and `portal/target/test-uploads`, not the live Portal database. The live Portal does not need to be running for JUnit tests.

## Applications Portal tests

macOS/Linux:

```bash
cd portal
bash ./mvnw -B -Dtest=ApplicationsRequirementsTest,ApplicationsEngineFailureTest,ApplicationsWebRequirementsTest test
```

Windows PowerShell, from the repository root:

```powershell
cd portal
.\mvnw.cmd -B "-Dtest=ApplicationsRequirementsTest,ApplicationsEngineFailureTest,ApplicationsWebRequirementsTest" test
```

These are requirement tests and intentionally fail when the vendor behaviour violates the oracle. A red assertion is evidence to investigate, not a reason to weaken the assertion. Compilation, connection and setup errors must be handled separately. Test identifiers map to `docs/test-cases.md`.

- `ApplicationsRequirementsTest`: real services/JPA with clean H2 fixtures; mocked Engine only. Traces submission, limits, transitions, mapping, ranking, pagination and cache isolation.
- `ApplicationsEngineFailureTest`: component test with a local WireMock HTTP 503; no real Engine call.
- `ApplicationsWebRequirementsTest`: MockMvc through real routes/security/services with clean H2 data. Tests direct application access, CSRF and refusal messages. This is HTTP integration, not a real-browser test.

## All Portal tests and coverage

```bash
cd portal
bash ./mvnw -B test -Dmaven.test.failure.ignore=true
```

The ignore flag lets JaCoCo produce its report after failed assertions; **BUILD SUCCESS is not proof that tests passed**. Read `target/surefire-reports/TEST-*.xml`, or rerun without that flag for a nonzero exit code. Coverage is `target/site/jacoco/index.html`; compare service-layer LINE coverage with MAINT-01's 70% requirement, and report branch coverage separately. Do not treat the vendor tests as independent requirement verification.

## Applications Engine API tests

In one terminal, from the repository root:

```bash
java -jar engine/uniplace-engine.jar
```

In a second terminal, from the repository root:

```bash
python3 tests/api/test_applications_engine.py
```

For a non-default port, start `java -jar engine/uniplace-engine.jar 18081`, then use:

```bash
ENGINE_BASE_URL=http://127.0.0.1:18081/api/v1 python3 tests/api/test_applications_engine.py
```

Windows PowerShell equivalent:

```powershell
$env:ENGINE_BASE_URL = "http://127.0.0.1:18081/api/v1"
python tests/api/test_applications_engine.py
```

This suite uses the public API only and does not inspect or decompile Engine code. Expected values come from `engine/openapi.yaml` and the requirement IDs in the case matrix. Fixed request dates test contract calculations; they do not depend on the current system date. Raw requests, HTTP responses, timings, assertion failures and transport errors are saved in `tests/evidence/applications/engine-results.json`. Change the destination with `--output /path/to/results.json`. A nonzero exit code means failed assertions or execution errors; read both counts. The 500-candidate boundary timed out locally and remains Blocked pending investigation; do not count it as a validated functional defect.

## Refresh the evidence summary

After executing both suites, from the repository root:

```bash
python3 tests/tools/summarize_applications.py
```

This extracts only test names, counts, failure messages, timings and coverage into portable JSON; it does not copy Maven system properties or secrets. `tests/evidence/applications/summary.json` separates vendor tests from new requirement checks. Execution timestamps, hashes of test files and the tested vendor source commit establish provenance. New tests can be uncommitted during an evidence run; their SHA-256 values identify them precisely.

## CI and remaining suites

The Tests workflow runs the Portal suite and uploads Surefire, JaCoCo and simulated Assistant results. `applications-engine.yml` starts the supplied Engine, runs the Applications, Interviews and Offers API suites, and uploads each suite’s evidence even when an assertion fails. Known failures are left visible. Additional member-owned suites should document their setup and commands here as they are implemented.

| Folder | Suite |
| --- | --- |
| `tests/api/` | Engine API tests (black-box) |
| `tests/e2e/` | End-to-end tests (for example Playwright) |
| `tests/performance/` | Performance scripts and results (JMeter `.jmx` or k6) |
| `tests/ai-eval/` | AI Assistant evaluation scripts and raw outputs |

Every test names the requirement and the designed test case it implements.

## Final report follow-up runs

With JDK 17, run the new Interviews and Offers service checks and the simulated AI evaluation from `portal` with `bash ./mvnw -B -Dtest=PlacementRequirementsTest,SimulatedAssistantEvaluationTest test`. The report contains the expected requirement failures. Use the Surefire report for the outcomes. Start the local Engine on port 8081 and run `python3 tests/api/test_interviews.py` from the repository root for the 13 executable scheduling contract cases. See `docs/final-report-validation.md` and `tests/evidence/final-report/`.

## Interviews module — focused automated test

The Interviews service tests are located in:

`portal/src/test/java/com/halcyon/uniplace/service/InterviewServiceTest.java`

To run only this test class, open a terminal in the `portal` directory and run:

**Windows PowerShell**

```powershell
.\mvnw.cmd -Dtest=InterviewServiceTest test
```

**macOS / Linux**

```bash
./mvnw -Dtest=InterviewServiceTest test
```

The focused test class uses JUnit 5, Spring Boot Test and Mockito. It contains five tests covering:

- Creating an interview with a valid slot.
- Displaying conflicts returned by the Engine.
- Refusing an end-before-start time without calling the Engine.
- Returning an application to `SHORTLISTED` after cancellation.
- Enforcing the one-reschedule-request rule.

**Verified result:** 5 tests run, 5 passed, 0 failures, 0 errors and 0 skipped.

These automated tests cover Portal `InterviewService` behaviour. They are separate from the manual black-box checks performed against the Engine API endpoint `POST /api/v1/schedule/validate`. The manual API results are documented in `docs/test-cases.md`.

## Offers & Allowance: Engine API tests (OFF-05)

Black-box tests for `POST /api/v1/allowance`. They cover duration, transport supplement, monthly cap, late-days penalty, month-end dates, rounding and invalid input (test cases OFF-TC-01 to OFF-TC-25 in `docs/test-cases.md`). Each expected value is computed by an independent oracle written from `engine/openapi.yaml`.

From the repository root, start the Engine in one terminal:

    java -jar engine\uniplace-engine.jar

Then, in a second terminal, run:

    python tests/api/test_allowance.py

Result on 29 November 2026: 25 cases, 20 passed, 5 failed (OFF-TC-06, OFF-TC-07, OFF-TC-14, OFF-TC-16, OFF-TC-19). The failures are reported in GitHub issues #32, #33, #34 and #35.

### Rubric follow-up checks

- Run `cd portal && bash ./mvnw -Dtest=PromptBuilderRequirementsTest test` for the four local prompt contract checks. They use fictional data and make no provider calls.
- With the Engine on port 8081, run `python3 tests/api/test_interviews.py` from the repository root. Cases INT-TC-20 to INT-TC-22 require HTTP 400 and the expected field.
- Run `python3 tests/api/test_engine_performance.py` from the repository root. PERF-02 uses three warm-ups and 20 sequential measured requests per workload. The benchmark reports nearest-rank p95 for completed workloads. A warm-up timeout is reported as blocked.
- The captured results are under `tests/evidence/rubric-followup/`.

### Local ranking volume benchmark

Run `python3 tests/api/benchmark_rank.py --output /tmp/uniplace-ranking.json` from the repository root. The script starts a fresh local Engine per candidate count on port 18081. It warms each size three times and measures 20 serial requests at 50, 100, 150 and 200 candidates. It records full-response times, request timeouts and returned counts. Compare the nearest-rank p95 at 200 candidates with the 500 ms PERF-02 limit. The smaller workloads are diagnostic. This benchmark runs locally, outside CI.

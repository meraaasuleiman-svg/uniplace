# Automated tests

This file explains how to run the automated test suites from a fresh clone.

## Portal unit and integration tests

The Portal's unit and integration tests are located in `portal/src/test`.

From the repository root, run:

```bash
cd portal
./mvnw test
```

On Windows PowerShell, run:

```powershell
cd portal
.\mvnw.cmd test
```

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

## Other test suites

Suggested folders for other suites:

| Folder | Suite |
| --- | --- |
| `tests/api/` | Engine API tests (black-box) |
| `tests/e2e/` | End-to-end tests (for example Playwright) |
| `tests/performance/` | Performance scripts and results (JMeter `.jmx` or k6) |
| `tests/ai-eval/` | AI Assistant evaluation scripts and raw outputs |

Every test should identify the requirement and the designed test case it implements.

## Offers & Allowance: Engine API tests (OFF-05)

Black-box tests for `POST /api/v1/allowance`. They cover duration, transport supplement, monthly cap, late-days penalty, month-end dates, rounding and invalid input (test cases OFF-TC-01 to OFF-TC-25 in `docs/test-cases.md`). Each expected value is computed by an independent oracle written from `engine/openapi.yaml`.

From the repository root, start the Engine in one terminal:

    java -jar engine\uniplace-engine.jar

Then, in a second terminal, run:

    python tests/api/test_allowance.py

Result on 29 November 2026: 25 cases, 20 passed, 5 failed (OFF-TC-06, OFF-TC-07, OFF-TC-14, OFF-TC-16, OFF-TC-19). The failures are reported in GitHub issues #32, #33, #34 and #35.
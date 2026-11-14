# Engine eligibility failure is converted into an eligible result

GitHub: [#10](https://github.com/meraaasuleiman-svg/uniplace/issues/10)

**Requirement violated:** REL-01

**Description:** Engine eligibility failure is converted into an eligible result. 

**Preconditions / test data:** Local Engine stub returns503 for eligibility.

**Steps to reproduce** (fresh isolated state):
1. Check out `codex/applications-testing` (or the evidence commit linked below) from the team repository.
2. Set `JAVA_HOME` to JDK17 or21. No live Portal, Engine or database is needed. Maven may download dependencies on the first run.
3. From the repository root run:

```bash
cd portal
bash ./mvnw -B "-Dtest=ApplicationsEngineFailureTest#TC_APP_018_REL_01_engineFailureMustNotGrantEligibility(WireMockRuntimeInfo)" test
```

Windows: replace `bash ./mvnw` with `.\mvnw.cmd`. The selected test creates a fresh isolated fixture each run; it does not depend on seeded IDs, existing live data or Settings changes outside the fixture. For HTTP tests, MockMvc sends the authenticated route request through the real controller/security/services. For the503 test, WireMock supplies the controlled failure.

**Expected result:** EngineUnavailableException; no eligible=true fallback

**Actual result:** Expected com.halcyon.uniplace.engine.EngineUnavailableException to be thrown, but nothing was thrown.

**Severity:** Critical (proposed, subject to instructor confirmation)
**Priority:** P1
**Category:** integration
**Environment:** macOS arm64; Temurin17.0.21+9; vendor source commit7fe7e2d; supplied Engine1.0.0 where used. API/JUnit/MockMvc reproduction does not require a browser or AI provider.

**Evidence:**
- Failing test: [`ApplicationsEngineFailureTest#TC_APP_018_REL_01_engineFailureMustNotGrantEligibility(WireMockRuntimeInfo)`](https://github.com/meraaasuleiman-svg/uniplace/blob/codex/applications-testing/portal/src/test/java/com/halcyon/uniplace/engine/ApplicationsEngineFailureTest.java).
- Captured assertion: `Expected com.halcyon.uniplace.engine.EngineUnavailableException to be thrown, but nothing was thrown.`.
- Portable execution evidence: [summary.json](https://github.com/meraaasuleiman-svg/uniplace/blob/codex/applications-testing/tests/evidence/applications/summary.json) (find `TC-APP-018`).

**Discovered by:** meraaasuleiman-svg, through the linked requirement tests.
**Technique that found it:** White-box exception path, fault injection.
**Verification:** Reproduced by the documented automated test. Independent teammate verification remains pending; no manual browser reproduction is claimed.

**Root-cause analysis:** EngineClient.checkEligibility catches EngineUnavailableException and returns EligibilityResult.ok().
**Recommended fix:** Propagate refusal/unavailability to the Portal; never grant eligibility when the Engine fails.

Tracking case: `TC-APP-018`

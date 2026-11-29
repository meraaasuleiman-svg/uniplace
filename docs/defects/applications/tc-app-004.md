# WITHDRAWN applications still consume the active-application limit

GitHub: [#2](https://github.com/meraaasuleiman-svg/uniplace/issues/2)

**Requirement violated:** APP-02

**Description:** WITHDRAWN applications still consume the active-application limit. 

**Preconditions / test data:** Same student has one WITHDRAWN and one SUBMITTED application.

**Steps to reproduce** (fresh isolated state):
1. Check out `codex/applications-testing` (or the evidence commit linked below) from the team repository.
2. Set `JAVA_HOME` to JDK17 or21. No live Portal, Engine or database is needed. Maven may download dependencies on the first run.
3. From the repository root run:

```bash
cd portal
bash ./mvnw -B "-Dtest=ApplicationsRequirementsTest#TC_APP_004_APP_02_withdrawnDoesNotConsumeAnActiveSlot" test
```

Windows: replace `bash ./mvnw` with `.\mvnw.cmd`. The selected test creates a fresh isolated fixture each run; it does not depend on seeded IDs, existing live data or Settings changes outside the fixture. For HTTP tests, MockMvc sends the authenticated route request through the real controller/security/services. For the503 test, WireMock supplies the controlled failure.

**Expected result:** Count is1; WITHDRAWN is excluded

**Actual result:** expected: <1> but was: <2>

**Severity:** Major (proposed, subject to instructor confirmation)
**Priority:** P2
**Category:** functional
**Environment:** macOS arm64; Temurin17.0.21+9; vendor source commit7fe7e2d; supplied Engine1.0.0 where used. API/JUnit/MockMvc reproduction does not require a browser or AI provider.

**Evidence:**
- Failing test: [`ApplicationsRequirementsTest#TC_APP_004_APP_02_withdrawnDoesNotConsumeAnActiveSlot`](https://github.com/meraaasuleiman-svg/uniplace/blob/codex/applications-testing/portal/src/test/java/com/halcyon/uniplace/service/ApplicationsRequirementsTest.java).
- Captured assertion: `expected: <1> but was: <2>`.
- Portable execution evidence: [summary.json](https://github.com/meraaasuleiman-svg/uniplace/blob/codex/applications-testing/tests/evidence/applications/summary.json) (find `TC-APP-004`).

**Discovered by:** meraaasuleiman-svg, through the linked requirement tests.
**Technique that found it:** White-box predicate, state partition.
**Verification:** Reproduced by the documented automated test. Independent teammate verification remains pending; no manual browser reproduction is claimed.

**Root-cause analysis:** ApplicationService.countActive excludes REJECTED and ACCEPTED but not WITHDRAWN.
**Recommended fix:** Count the explicit ApplicationState.ACTIVE set; test every terminal state.

Tracking case: `TC-APP-004`

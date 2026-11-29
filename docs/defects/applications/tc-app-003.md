# PROBATION students receive the GOOD-standing application limit

GitHub: [#1](https://github.com/meraaasuleiman-svg/uniplace/issues/1)

**Requirement violated:** APP-02

**Description:** PROBATION students receive the GOOD-standing application limit. 

**Preconditions / test data:** Create a student with GPA1.80 and standing PROBATION; default Settings limit2.

**Steps to reproduce** (fresh isolated state):
1. Check out `codex/applications-testing` (or the evidence commit linked below) from the team repository.
2. Set `JAVA_HOME` to JDK17 or21. No live Portal, Engine or database is needed. Maven may download dependencies on the first run.
3. From the repository root run:

```bash
cd portal
bash ./mvnw -B "-Dtest=ApplicationsRequirementsTest#TC_APP_003_APP_02_probationUsesLimitTwo" test
```

Windows: replace `bash ./mvnw` with `.\mvnw.cmd`. The selected test creates a fresh isolated fixture each run; it does not depend on seeded IDs, existing live data or Settings changes outside the fixture. For HTTP tests, MockMvc sends the authenticated route request through the real controller/security/services. For the503 test, WireMock supplies the controlled failure.

**Expected result:** Limit is2

**Actual result:** expected: <2> but was: <5>

**Severity:** Major (proposed, subject to instructor confirmation)
**Priority:** P2
**Category:** functional
**Environment:** macOS arm64; Temurin17.0.21+9; vendor source commit7fe7e2d; supplied Engine1.0.0 where used. API/JUnit/MockMvc reproduction does not require a browser or AI provider.

**Evidence:**
- Failing test: [`ApplicationsRequirementsTest#TC_APP_003_APP_02_probationUsesLimitTwo`](https://github.com/meraaasuleiman-svg/uniplace/blob/codex/applications-testing/portal/src/test/java/com/halcyon/uniplace/service/ApplicationsRequirementsTest.java).
- Captured assertion: `expected: <2> but was: <5>`.
- Portable execution evidence: [summary.json](https://github.com/meraaasuleiman-svg/uniplace/blob/codex/applications-testing/tests/evidence/applications/summary.json) (find `TC-APP-003`).

**Discovered by:** meraaasuleiman-svg, through the linked requirement tests.
**Technique that found it:** White-box branch, equivalence partition.
**Verification:** Reproduced by the documented automated test. Independent teammate verification remains pending; no manual browser reproduction is claimed.

**Root-cause analysis:** ApplicationService.activeLimitFor compares the String PROBATION to a Standing enum, so the probation branch is never selected.
**Recommended fix:** Compare Standing.PROBATION to the enum and test both configurable limits.

Tracking case: `TC-APP-003`

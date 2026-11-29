# Eligibility request sends the default GPA instead of the posting minimum

GitHub: [#7](https://github.com/meraaasuleiman-svg/uniplace/issues/7)

**Requirement violated:** APP-04, POS-01

**Description:** Eligibility request sends the default GPA instead of the posting minimum. 

**Preconditions / test data:** Posting minimum GPA3.50; default minimum GPA2.00.

**Steps to reproduce** (fresh isolated state):
1. Check out `codex/applications-testing` (or the evidence commit linked below) from the team repository.
2. Set `JAVA_HOME` to JDK17 or21. No live Portal, Engine or database is needed. Maven may download dependencies on the first run.
3. From the repository root run:

```bash
cd portal
bash ./mvnw -B "-Dtest=ApplicationsRequirementsTest#TC_APP_012_APP_04_eligibilityUsesPostingGpa" test
```

Windows: replace `bash ./mvnw` with `.\mvnw.cmd`. The selected test creates a fresh isolated fixture each run; it does not depend on seeded IDs, existing live data or Settings changes outside the fixture. For HTTP tests, MockMvc sends the authenticated route request through the real controller/security/services. For the503 test, WireMock supplies the controlled failure.

**Expected result:** Request minGpa3.50, from the posting

**Actual result:** expected: <0> but was: <1>

**Severity:** Major (proposed, subject to instructor confirmation)
**Priority:** P1
**Category:** integration
**Environment:** macOS arm64; Temurin17.0.21+9; vendor source commit7fe7e2d; supplied Engine1.0.0 where used. API/JUnit/MockMvc reproduction does not require a browser or AI provider.

**Evidence:**
- Failing test: [`ApplicationsRequirementsTest#TC_APP_012_APP_04_eligibilityUsesPostingGpa`](https://github.com/meraaasuleiman-svg/uniplace/blob/codex/applications-testing/portal/src/test/java/com/halcyon/uniplace/service/ApplicationsRequirementsTest.java).
- Captured assertion: `expected: <0> but was: <1>`.
- Portable execution evidence: [summary.json](https://github.com/meraaasuleiman-svg/uniplace/blob/codex/applications-testing/tests/evidence/applications/summary.json) (find `TC-APP-012`).

**Discovered by:** meraaasuleiman-svg, through the linked requirement tests.
**Technique that found it:** White-box data flow.
**Verification:** Reproduced by the documented automated test. Independent teammate verification remains pending; no manual browser reproduction is claimed.

**Root-cause analysis:** EngineRequestMapper.toEligibilityRequest reads DEFAULT_MIN_GPA instead of posting.getMinGpa().
**Recommended fix:** Send the posting-specific minimum to the Engine and test when it differs from the default.

Tracking case: `TC-APP-012`

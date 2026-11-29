# Shortlisting at the exact threshold incorrectly requires an override

GitHub: [#4](https://github.com/meraaasuleiman-svg/uniplace/issues/4)

**Requirement violated:** APP-07

**Description:** Shortlisting at the exact threshold incorrectly requires an override. 

**Preconditions / test data:** SUBMITTED application with score60; default shortlist threshold60.

**Steps to reproduce** (fresh isolated state):
1. Check out `codex/applications-testing` (or the evidence commit linked below) from the team repository.
2. Set `JAVA_HOME` to JDK17 or21. No live Portal, Engine or database is needed. Maven may download dependencies on the first run.
3. From the repository root run:

```bash
cd portal
bash ./mvnw -B "-Dtest=ApplicationsRequirementsTest#TC_APP_008_APP_07_thresholdEqualityNeedsNoOverride" test
```

Windows: replace `bash ./mvnw` with `.\mvnw.cmd`. The selected test creates a fresh isolated fixture each run; it does not depend on seeded IDs, existing live data or Settings changes outside the fixture. For HTTP tests, MockMvc sends the authenticated route request through the real controller/security/services. For the503 test, WireMock supplies the controlled failure.

**Expected result:** SHORTLISTED without override

**Actual result:** Unexpected exception thrown: com.halcyon.uniplace.service.BusinessRuleException: The match score 60 is below the shortlist threshold 60. Give a justification to shortlist it anyway.

**Severity:** Major (proposed, subject to instructor confirmation)
**Priority:** P2
**Category:** functional
**Environment:** macOS arm64; Temurin17.0.21+9; vendor source commit7fe7e2d; supplied Engine1.0.0 where used. API/JUnit/MockMvc reproduction does not require a browser or AI provider.

**Evidence:**
- Failing test: [`ApplicationsRequirementsTest#TC_APP_008_APP_07_thresholdEqualityNeedsNoOverride`](https://github.com/meraaasuleiman-svg/uniplace/blob/codex/applications-testing/portal/src/test/java/com/halcyon/uniplace/service/ApplicationsRequirementsTest.java).
- Captured assertion: `Unexpected exception thrown: com.halcyon.uniplace.service.BusinessRuleException: The match score 60 is below the shortlist threshold 60. Give a justification to shortlist it anyway.`.
- Portable execution evidence: [summary.json](https://github.com/meraaasuleiman-svg/uniplace/blob/codex/applications-testing/tests/evidence/applications/summary.json) (find `TC-APP-008`).

**Discovered by:** meraaasuleiman-svg, through the linked requirement tests.
**Technique that found it:** Boundary value, white-box branch.
**Verification:** Reproduced by the documented automated test. Independent teammate verification remains pending; no manual browser reproduction is claimed.

**Root-cause analysis:** ApplicationService.shortlist uses score <= threshold to decide that an override is needed.
**Recommended fix:** Use score < threshold and keep below/equal/above boundary tests.

Tracking case: `TC-APP-008`

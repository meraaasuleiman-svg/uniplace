# Rejected application submission loses the motivation letter

GitHub: [#12](https://github.com/meraaasuleiman-svg/uniplace/issues/12)

**Requirement violated:** USA-06

**Description:** Rejected application submission loses the motivation letter. 

**Preconditions / test data:** Authenticated student; OPEN posting.

**Steps to reproduce** (fresh isolated state):
1. Check out `codex/applications-testing` (or the evidence commit linked below) from the team repository.
2. Set `JAVA_HOME` to JDK17 or21. No live Portal, Engine or database is needed. Maven may download dependencies on the first run.
3. From the repository root run:

```bash
cd portal
bash ./mvnw -B "-Dtest=ApplicationsWebRequirementsTest#TC_APP_020_USA_06_invalidLetterIsPreserved" test
```

Windows: replace `bash ./mvnw` with `.\mvnw.cmd`. The selected test creates a fresh isolated fixture each run; it does not depend on seeded IDs, existing live data or Settings changes outside the fixture. For HTTP tests, MockMvc sends the authenticated route request through the real controller/security/services. For the503 test, WireMock supplies the controlled failure.

**Expected result:** Redirect preserves letter in flash/form state

**Actual result:** Flash attribute 'letter' expected:<My short letter> but was:<null>

**Severity:** Minor (proposed, subject to instructor confirmation)
**Priority:** P2
**Category:** ui
**Environment:** macOS arm64; Temurin17.0.21+9; vendor source commit7fe7e2d; supplied Engine1.0.0 where used. API/JUnit/MockMvc reproduction does not require a browser or AI provider.

**Evidence:**
- Failing test: [`ApplicationsWebRequirementsTest#TC_APP_020_USA_06_invalidLetterIsPreserved`](https://github.com/meraaasuleiman-svg/uniplace/blob/codex/applications-testing/portal/src/test/java/com/halcyon/uniplace/web/ApplicationsWebRequirementsTest.java).
- Captured assertion: `Flash attribute 'letter' expected:<My short letter> but was:<null>`.
- Portable execution evidence: [summary.json](https://github.com/meraaasuleiman-svg/uniplace/blob/codex/applications-testing/tests/evidence/applications/summary.json) (find `TC-APP-020`).

**Discovered by:** meraaasuleiman-svg, through the linked requirement tests.
**Technique that found it:** Error-path usability.
**Verification:** Reproduced by the documented automated test. Independent teammate verification remains pending; no manual browser reproduction is claimed.

**Root-cause analysis:** The BusinessRuleException branch in ApplicationController.apply does not add the letter as a flash attribute.
**Recommended fix:** Preserve submitted inputs for every refused submission path.

Tracking case: `TC-APP-020`

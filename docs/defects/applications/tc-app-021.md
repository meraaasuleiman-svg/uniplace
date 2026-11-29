# Application refusal hides the specific validation rule

GitHub: [#13](https://github.com/meraaasuleiman-svg/uniplace/issues/13)

**Requirement violated:** USA-01

**Description:** Application refusal hides the specific validation rule. 

**Preconditions / test data:** Same HTTP fixture as020.

**Steps to reproduce** (fresh isolated state):
1. Check out `codex/applications-testing` (or the evidence commit linked below) from the team repository.
2. Set `JAVA_HOME` to JDK17 or21. No live Portal, Engine or database is needed. Maven may download dependencies on the first run.
3. From the repository root run:

```bash
cd portal
bash ./mvnw -B "-Dtest=ApplicationsWebRequirementsTest#TC_APP_021_USA_01_refusalExplainsLetterRule" test
```

Windows: replace `bash ./mvnw` with `.\mvnw.cmd`. The selected test creates a fresh isolated fixture each run; it does not depend on seeded IDs, existing live data or Settings changes outside the fixture. For HTTP tests, MockMvc sends the authenticated route request through the real controller/security/services. For the503 test, WireMock supplies the controlled failure.

**Expected result:** Error explains letter must have between100 and2000 characters

**Actual result:** Flash attribute 'error' Expected: a string containing "between 100 and 2000"      but: was "Unable to submit your application. Please check the posting and try again."

**Severity:** Minor (proposed, subject to instructor confirmation)
**Priority:** P2
**Category:** ui
**Environment:** macOS arm64; Temurin17.0.21+9; vendor source commit7fe7e2d; supplied Engine1.0.0 where used. API/JUnit/MockMvc reproduction does not require a browser or AI provider.

**Evidence:**
- Failing test: [`ApplicationsWebRequirementsTest#TC_APP_021_USA_01_refusalExplainsLetterRule`](https://github.com/meraaasuleiman-svg/uniplace/blob/codex/applications-testing/portal/src/test/java/com/halcyon/uniplace/web/ApplicationsWebRequirementsTest.java).
- Captured assertion: `Flash attribute 'error' Expected: a string containing "between 100 and 2000"      but: was "Unable to submit your application. Please check the posting and try again."`.
- Portable execution evidence: [summary.json](https://github.com/meraaasuleiman-svg/uniplace/blob/codex/applications-testing/tests/evidence/applications/summary.json) (find `TC-APP-021`).

**Discovered by:** meraaasuleiman-svg, through the linked requirement tests.
**Technique that found it:** Error-path usability.
**Verification:** Reproduced by the documented automated test. Independent teammate verification remains pending; no manual browser reproduction is claimed.

**Root-cause analysis:** The BusinessRuleException branch replaces the detailed service message with a generic error.
**Recommended fix:** Display the specific safe validation reason while preserving the submitted fields.

Tracking case: `TC-APP-021`

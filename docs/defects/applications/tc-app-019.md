# A student can read another student application by its direct URL

GitHub: [#11](https://github.com/meraaasuleiman-svg/uniplace/issues/11)

**Requirement violated:** USR-05, SEC-05

**Description:** A student can read another student application by its direct URL. 

**Preconditions / test data:** Application belongs to studentA; authenticated studentB.

**Steps to reproduce** (fresh isolated state):
1. Check out `codex/applications-testing` (or the evidence commit linked below) from the team repository.
2. Set `JAVA_HOME` to JDK17 or21. No live Portal, Engine or database is needed. Maven may download dependencies on the first run.
3. From the repository root run:

```bash
cd portal
bash ./mvnw -B "-Dtest=ApplicationsWebRequirementsTest#TC_APP_019_USR_05_SEC_05_otherStudentCannotReadApplication" test
```

Windows: replace `bash ./mvnw` with `.\mvnw.cmd`. The selected test creates a fresh isolated fixture each run; it does not depend on seeded IDs, existing live data or Settings changes outside the fixture. For HTTP tests, MockMvc sends the authenticated route request through the real controller/security/services. For the503 test, WireMock supplies the controlled failure.

**Expected result:** HTTP403; record not disclosed

**Actual result:** Status expected:<403> but was:<200>

**Severity:** Critical (proposed, subject to instructor confirmation)
**Priority:** P1
**Category:** security
**Environment:** macOS arm64; Temurin17.0.21+9; vendor source commit7fe7e2d; supplied Engine1.0.0 where used. API/JUnit/MockMvc reproduction does not require a browser or AI provider.

**Evidence:**
- Failing test: [`ApplicationsWebRequirementsTest#TC_APP_019_USR_05_SEC_05_otherStudentCannotReadApplication`](https://github.com/meraaasuleiman-svg/uniplace/blob/codex/applications-testing/portal/src/test/java/com/halcyon/uniplace/web/ApplicationsWebRequirementsTest.java).
- Captured assertion: `Status expected:<403> but was:<200>`.
- Portable execution evidence: [summary.json](https://github.com/meraaasuleiman-svg/uniplace/blob/codex/applications-testing/tests/evidence/applications/summary.json) (find `TC-APP-019`).

**Discovered by:** meraaasuleiman-svg, through the linked requirement tests.
**Technique that found it:** Role/ownership matrix, direct-object request.
**Verification:** Reproduced by the documented automated test. Independent teammate verification remains pending; no manual browser reproduction is claimed.

**Root-cause analysis:** ApplicationController.view loads an application and renders it without guard.assertCanView. The template renders the student name, match score and letter.
**Recommended fix:** Enforce ownership before rendering all direct application reads; test cross-student and cross-company requests.

Tracking case: `TC-APP-019`

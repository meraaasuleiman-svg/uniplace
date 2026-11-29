# Eligibility request drops the student prior-internship count

GitHub: [#8](https://github.com/meraaasuleiman-svg/uniplace/issues/8)

**Requirement violated:** APP-04, STU-04; /eligibility contract

**Description:** Eligibility request drops the student prior-internship count. 

**Preconditions / test data:** PROBATION student with two prior internships.

**Steps to reproduce** (fresh isolated state):
1. Check out `codex/applications-testing` (or the evidence commit linked below) from the team repository.
2. Set `JAVA_HOME` to JDK17 or21. No live Portal, Engine or database is needed. Maven may download dependencies on the first run.
3. From the repository root run:

```bash
cd portal
bash ./mvnw -B "-Dtest=ApplicationsRequirementsTest#TC_APP_013_APP_04_eligibilityIncludesPriorInternships" test
```

Windows: replace `bash ./mvnw` with `.\mvnw.cmd`. The selected test creates a fresh isolated fixture each run; it does not depend on seeded IDs, existing live data or Settings changes outside the fixture. For HTTP tests, MockMvc sends the authenticated route request through the real controller/security/services. For the503 test, WireMock supplies the controlled failure.

**Expected result:** Request priorInternships2

**Actual result:** expected: <2> but was: <0>

**Severity:** Major (proposed, subject to instructor confirmation)
**Priority:** P1
**Category:** integration
**Environment:** macOS arm64; Temurin17.0.21+9; vendor source commit7fe7e2d; supplied Engine1.0.0 where used. API/JUnit/MockMvc reproduction does not require a browser or AI provider.

**Evidence:**
- Failing test: [`ApplicationsRequirementsTest#TC_APP_013_APP_04_eligibilityIncludesPriorInternships`](https://github.com/meraaasuleiman-svg/uniplace/blob/codex/applications-testing/portal/src/test/java/com/halcyon/uniplace/service/ApplicationsRequirementsTest.java).
- Captured assertion: `expected: <2> but was: <0>`.
- Portable execution evidence: [summary.json](https://github.com/meraaasuleiman-svg/uniplace/blob/codex/applications-testing/tests/evidence/applications/summary.json) (find `TC-APP-013`).

**Discovered by:** meraaasuleiman-svg, through the linked requirement tests.
**Technique that found it:** White-box data flow.
**Verification:** Reproduced by the documented automated test. Independent teammate verification remains pending; no manual browser reproduction is claimed.

**Root-cause analysis:** EngineRequestMapper never assigns EligibilityRequest.priorInternships, leaving the primitive default0.
**Recommended fix:** Populate priorInternships from the student; verify probation students with0,1,2 internships.

Tracking case: `TC-APP-013`

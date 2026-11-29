# An accepted application can be withdrawn through the service route

GitHub: [#5](https://github.com/meraaasuleiman-svg/uniplace/issues/5)

**Requirement violated:** APP-06, APP-08

**Description:** An accepted application can be withdrawn through the service route. 

**Preconditions / test data:** Student owns an ACCEPTED application.

**Steps to reproduce** (fresh isolated state):
1. Check out `codex/applications-testing` (or the evidence commit linked below) from the team repository.
2. Set `JAVA_HOME` to JDK17 or21. No live Portal, Engine or database is needed. Maven may download dependencies on the first run.
3. From the repository root run:

```bash
cd portal
bash ./mvnw -B "-Dtest=ApplicationsRequirementsTest#TC_APP_009_APP_06_APP_08_acceptedCannotBeWithdrawn" test
```

Windows: replace `bash ./mvnw` with `.\mvnw.cmd`. The selected test creates a fresh isolated fixture each run; it does not depend on seeded IDs, existing live data or Settings changes outside the fixture. For HTTP tests, MockMvc sends the authenticated route request through the real controller/security/services. For the503 test, WireMock supplies the controlled failure.

**Expected result:** Refused; persisted state remains ACCEPTED

**Actual result:** Expected com.halcyon.uniplace.service.BusinessRuleException to be thrown, but nothing was thrown.

**Severity:** Major (proposed, subject to instructor confirmation)
**Priority:** P1
**Category:** state
**Environment:** macOS arm64; Temurin17.0.21+9; vendor source commit7fe7e2d; supplied Engine1.0.0 where used. API/JUnit/MockMvc reproduction does not require a browser or AI provider.

**Evidence:**
- Failing test: [`ApplicationsRequirementsTest#TC_APP_009_APP_06_APP_08_acceptedCannotBeWithdrawn`](https://github.com/meraaasuleiman-svg/uniplace/blob/codex/applications-testing/portal/src/test/java/com/halcyon/uniplace/service/ApplicationsRequirementsTest.java).
- Captured assertion: `Expected com.halcyon.uniplace.service.BusinessRuleException to be thrown, but nothing was thrown.`.
- Portable execution evidence: [summary.json](https://github.com/meraaasuleiman-svg/uniplace/blob/codex/applications-testing/tests/evidence/applications/summary.json) (find `TC-APP-009`).

**Discovered by:** meraaasuleiman-svg, through the linked requirement tests.
**Technique that found it:** State transition, direct-service negative.
**Verification:** Reproduced by the documented automated test. Independent teammate verification remains pending; no manual browser reproduction is claimed.

**Root-cause analysis:** ApplicationService.withdraw directly sets WITHDRAWN and bypasses ApplicationStateMachine. The controller exposes this method to POST requests.
**Recommended fix:** Enforce allowed state transitions for withdrawal and preserve ACCEPTED as terminal.

Tracking case: `TC-APP-009`

# A student cannot reapply after rejection while the posting remains open

GitHub: [#3](https://github.com/meraaasuleiman-svg/uniplace/issues/3)

**Requirement violated:** APP-03

**Description:** A student cannot reapply after rejection while the posting remains open. 

**Preconditions / test data:** Student has a REJECTED application to a still OPEN posting.

**Steps to reproduce** (fresh isolated state):
1. Check out `codex/applications-testing` (or the evidence commit linked below) from the team repository.
2. Set `JAVA_HOME` to JDK17 or21. No live Portal, Engine or database is needed. Maven may download dependencies on the first run.
3. From the repository root run:

```bash
cd portal
bash ./mvnw -B "-Dtest=ApplicationsRequirementsTest#TC_APP_005_APP_03_canReapplyAfterRejection" test
```

Windows: replace `bash ./mvnw` with `.\mvnw.cmd`. The selected test creates a fresh isolated fixture each run; it does not depend on seeded IDs, existing live data or Settings changes outside the fixture. For HTTP tests, MockMvc sends the authenticated route request through the real controller/security/services. For the503 test, WireMock supplies the controlled failure.

**Expected result:** New SUBMITTED application saved; old rejected record retained

**Actual result:** Unexpected exception thrown: com.halcyon.uniplace.service.BusinessRuleException: You already have an active application for this posting.

**Severity:** Major (proposed, subject to instructor confirmation)
**Priority:** P2
**Category:** state
**Environment:** macOS arm64; Temurin17.0.21+9; vendor source commit7fe7e2d; supplied Engine1.0.0 where used. API/JUnit/MockMvc reproduction does not require a browser or AI provider.

**Evidence:**
- Failing test: [`ApplicationsRequirementsTest#TC_APP_005_APP_03_canReapplyAfterRejection`](https://github.com/meraaasuleiman-svg/uniplace/blob/codex/applications-testing/portal/src/test/java/com/halcyon/uniplace/service/ApplicationsRequirementsTest.java).
- Captured assertion: `Unexpected exception thrown: com.halcyon.uniplace.service.BusinessRuleException: You already have an active application for this posting.`.
- Portable execution evidence: [summary.json](https://github.com/meraaasuleiman-svg/uniplace/blob/codex/applications-testing/tests/evidence/applications/summary.json) (find `TC-APP-005`).

**Discovered by:** meraaasuleiman-svg, through the linked requirement tests.
**Technique that found it:** State transition.
**Verification:** Reproduced by the documented automated test. Independent teammate verification remains pending; no manual browser reproduction is claimed.

**Root-cause analysis:** The duplicate check uses stateNot(WITHDRAWN), so a REJECTED historical record is treated as active.
**Recommended fix:** Use the explicit active-state predicate for duplicate checks; preserve rejected history.

Tracking case: `TC-APP-005`

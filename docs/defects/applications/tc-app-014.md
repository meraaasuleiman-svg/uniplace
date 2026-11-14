# Candidate ranking marks total seats rather than remaining seats

GitHub: [#9](https://github.com/meraaasuleiman-svg/uniplace/issues/9)

**Requirement violated:** APP-09

**Description:** Candidate ranking marks total seats rather than remaining seats. 

**Preconditions / test data:** Posting seats2, seatsTaken1; two active candidates; Engine stub honours supplied seats.

**Steps to reproduce** (fresh isolated state):
1. Check out `codex/applications-testing` (or the evidence commit linked below) from the team repository.
2. Set `JAVA_HOME` to JDK17 or21. No live Portal, Engine or database is needed. Maven may download dependencies on the first run.
3. From the repository root run:

```bash
cd portal
bash ./mvnw -B "-Dtest=ApplicationsRequirementsTest#TC_APP_014_APP_09_withinSeatsUsesRemainingCapacity" test
```

Windows: replace `bash ./mvnw` with `.\mvnw.cmd`. The selected test creates a fresh isolated fixture each run; it does not depend on seeded IDs, existing live data or Settings changes outside the fixture. For HTTP tests, MockMvc sends the authenticated route request through the real controller/security/services. For the503 test, WireMock supplies the controlled failure.

**Expected result:** Exactly one candidate marked within seats

**Actual result:** expected: <1> but was: <2>

**Severity:** Major (proposed, subject to instructor confirmation)
**Priority:** P1
**Category:** integration
**Environment:** macOS arm64; Temurin17.0.21+9; vendor source commit7fe7e2d; supplied Engine1.0.0 where used. API/JUnit/MockMvc reproduction does not require a browser or AI provider.

**Evidence:**
- Failing test: [`ApplicationsRequirementsTest#TC_APP_014_APP_09_withinSeatsUsesRemainingCapacity`](https://github.com/meraaasuleiman-svg/uniplace/blob/codex/applications-testing/portal/src/test/java/com/halcyon/uniplace/service/ApplicationsRequirementsTest.java).
- Captured assertion: `expected: <1> but was: <2>`.
- Portable execution evidence: [summary.json](https://github.com/meraaasuleiman-svg/uniplace/blob/codex/applications-testing/tests/evidence/applications/summary.json) (find `TC-APP-014`).

**Discovered by:** meraaasuleiman-svg, through the linked requirement tests.
**Technique that found it:** White-box data flow, capacity boundary.
**Verification:** Reproduced by the documented automated test. Independent teammate verification remains pending; no manual browser reproduction is claimed.

**Root-cause analysis:** RankingService sends posting.getSeats() even when seatsTaken is nonzero.
**Recommended fix:** Pass remaining seats and define Portal behaviour when remaining capacity is zero (Engine requires seats >=1).

Tracking case: `TC-APP-014`

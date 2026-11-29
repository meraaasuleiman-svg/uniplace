# Match-score cache reuses a different student skill score

GitHub: [#15](https://github.com/meraaasuleiman-svg/uniplace/issues/15)

**Requirement violated:** APP-04

**Description:** Match-score cache reuses a different student skill score. 

**Preconditions / test data:** Same posting requires Java; stub returns70 for Java and0 for SQL-only skills.

**Steps to reproduce** (fresh isolated state):
1. Check out `codex/applications-testing` (or the evidence commit linked below) from the team repository.
2. Set `JAVA_HOME` to JDK17 or21. No live Portal, Engine or database is needed. Maven may download dependencies on the first run.
3. From the repository root run:

```bash
cd portal
bash ./mvnw -B "-Dtest=ApplicationsRequirementsTest#TC_APP_025_APP_04_matchCacheSeparatesDifferentStudentSkills" test
```

Windows: replace `bash ./mvnw` with `.\mvnw.cmd`. The selected test creates a fresh isolated fixture each run; it does not depend on seeded IDs, existing live data or Settings changes outside the fixture. For HTTP tests, MockMvc sends the authenticated route request through the real controller/security/services. For the503 test, WireMock supplies the controlled failure.

**Expected result:** Scores70 then0; separate skill inputs do not reuse another score

**Actual result:** expected: <0> but was: <70>

**Severity:** Major (proposed, subject to instructor confirmation)
**Priority:** P1
**Category:** integration
**Environment:** macOS arm64; Temurin17.0.21+9; vendor source commit7fe7e2d; supplied Engine1.0.0 where used. API/JUnit/MockMvc reproduction does not require a browser or AI provider.

**Evidence:**
- Failing test: [`ApplicationsRequirementsTest#TC_APP_025_APP_04_matchCacheSeparatesDifferentStudentSkills`](https://github.com/meraaasuleiman-svg/uniplace/blob/codex/applications-testing/portal/src/test/java/com/halcyon/uniplace/service/ApplicationsRequirementsTest.java).
- Captured assertion: `expected: <0> but was: <70>`.
- Portable execution evidence: [summary.json](https://github.com/meraaasuleiman-svg/uniplace/blob/codex/applications-testing/tests/evidence/applications/summary.json) (find `TC-APP-025`).

**Discovered by:** meraaasuleiman-svg, through the linked requirement tests.
**Technique that found it:** White-box cache-key isolation.
**Verification:** Reproduced by the documented automated test. Independent teammate verification remains pending; no manual browser reproduction is claimed.

**Root-cause analysis:** MatchScoreService.key includes posting ID and required skills but ignores studentSkills.
**Recommended fix:** Include normalized student skills and all score-dependent posting inputs in the cache key; test cross-student and edited-posting isolation.

Tracking case: `TC-APP-025`

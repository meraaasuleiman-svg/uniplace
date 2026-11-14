# Engine aboveCut includes more candidates than the available seats

GitHub: [#22](https://github.com/meraaasuleiman-svg/uniplace/issues/22)

**Requirement violated:** APP-09; /rank contract

**Description:** Engine aboveCut includes more candidates than the available seats. 

**Preconditions / test data:** Two score70/GPA3 candidates: id1 at10:00, id2 at09:00 Qatar; seats1.

**Steps to reproduce** (fresh isolated state):
1. Check out `codex/applications-testing` from the repository and use JDK17 or21.
2. From the repository root start `java -jar engine/uniplace-engine.jar` (default port8081). The Engine is stateless; no Portal seed/reset or Settings changes are required.
3. Send the following JSON to `POST http://127.0.0.1:8081/api/v1/rank` with `Content-Type: application/json`. Use each request independently:

Request 1:
```json
{
  "seats": 1,
  "candidates": [
    {
      "applicationId": 1,
      "score": 70,
      "gpa": 3.0,
      "submittedAt": "2026-11-14T10:00:00+03:00"
    },
    {
      "applicationId": 2,
      "score": 70,
      "gpa": 3.0,
      "submittedAt": "2026-11-14T09:00:00+03:00"
    }
  ]
}
```
Observed HTTP 200:
```json
{
  "ranked": [
    2,
    1
  ],
  "aboveCut": [
    2,
    1
  ]
}
```


**Expected result:** ranked[2,1]; aboveCut[2]

**Actual result:** + [2, 1]

**Severity:** Major (proposed, subject to instructor confirmation)
**Priority:** P1
**Category:** functional
**Environment:** macOS arm64; Temurin17.0.21+9; vendor source commit7fe7e2d; supplied Engine1.0.0 where used. API/JUnit/MockMvc reproduction does not require a browser or AI provider.

**Evidence:**
- Raw request/response evidence: [engine-results.json](https://github.com/meraaasuleiman-svg/uniplace/blob/codex/applications-testing/tests/evidence/applications/engine-results.json) (find `TC-ENG-013`).
- Executable contract check: [test_applications_engine.py](https://github.com/meraaasuleiman-svg/uniplace/blob/codex/applications-testing/tests/api/test_applications_engine.py).
- Full suite command: `python3 tests/api/test_applications_engine.py` after starting the Engine.

**Discovered by:** meraaasuleiman-svg, through the linked requirement tests.
**Technique that found it:** Tie-break and cut boundary.
**Verification:** Reproduced by the documented automated test. Independent teammate verification remains pending; no manual browser reproduction is claimed.

**Root-cause analysis:** Engine source is unavailable. With seats1 and two candidates, aboveCut contains both IDs although ranked ordering is correct.
**Recommended fix:** Return precisely the first min(seats,candidate-count) IDs from ranked.

Tracking case: `TC-ENG-013`

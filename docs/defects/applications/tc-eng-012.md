# Engine ranking puts lower GPA first when match scores tie

GitHub: [#21](https://github.com/meraaasuleiman-svg/uniplace/issues/21)

**Requirement violated:** APP-09

**Description:** Engine ranking puts lower GPA first when match scores tie. This issue isolates ordering only; the separate seat-cut issue covers aboveCut.

**Preconditions / test data:** Candidates (id1,score60,GPA4), (id2,score90,GPA3), (id3,score90,GPA3.5); equal times; seats2.

**Steps to reproduce** (fresh isolated state):
1. Check out `codex/applications-testing` from the repository and use JDK17 or21.
2. From the repository root start `java -jar engine/uniplace-engine.jar` (default port8081). The Engine is stateless; no Portal seed/reset or Settings changes are required.
3. Send the following JSON to `POST http://127.0.0.1:8081/api/v1/rank` with `Content-Type: application/json`. Use each request independently:

Request 1:
```json
{
  "seats": 2,
  "candidates": [
    {
      "applicationId": 1,
      "score": 60,
      "gpa": 4.0,
      "submittedAt": "2026-11-14T09:00:00+03:00"
    },
    {
      "applicationId": 2,
      "score": 90,
      "gpa": 3.0,
      "submittedAt": "2026-11-14T09:00:00+03:00"
    },
    {
      "applicationId": 3,
      "score": 90,
      "gpa": 3.5,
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
    3,
    1
  ],
  "aboveCut": [
    2,
    3,
    1
  ]
}
```


**Expected result:** ranked[3,2,1]; aboveCut[3,2] This issue concerns ranked order; see the separate aboveCut report for the independent cut error.

**Actual result:** + [2, 3, 1]

**Severity:** Major (proposed, subject to instructor confirmation)
**Priority:** P1
**Category:** functional
**Environment:** macOS arm64; Temurin17.0.21+9; vendor source commit7fe7e2d; supplied Engine1.0.0 where used. API/JUnit/MockMvc reproduction does not require a browser or AI provider.

**Evidence:**
- Raw request/response evidence: [engine-results.json](https://github.com/meraaasuleiman-svg/uniplace/blob/codex/applications-testing/tests/evidence/applications/engine-results.json) (find `TC-ENG-012`).
- Executable contract check: [test_applications_engine.py](https://github.com/meraaasuleiman-svg/uniplace/blob/codex/applications-testing/tests/api/test_applications_engine.py).
- Full suite command: `python3 tests/api/test_applications_engine.py` after starting the Engine.

**Discovered by:** meraaasuleiman-svg, through the linked requirement tests.
**Technique that found it:** Ordered decision table.
**Verification:** Reproduced by the documented automated test. Independent teammate verification remains pending; no manual browser reproduction is claimed.

**Root-cause analysis:** Engine source is unavailable. Equal score90 candidates are ordered GPA3.0 then3.5. The independent aboveCut defect is tracked separately.
**Recommended fix:** Order by score descending, GPA descending, submission ascending, then application ID ascending.

Tracking case: `TC-ENG-012`

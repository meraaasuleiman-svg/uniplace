# Engine expires a transcript on its valid 180th day

GitHub: [#17](https://github.com/meraaasuleiman-svg/uniplace/issues/17)

**Requirement violated:** STU-04, APP-04

**Description:** Engine expires a transcript on its valid 180th day. 

**Preconditions / test data:** asOf2026-11-14, other rules pass.

**Steps to reproduce** (fresh isolated state):
1. Check out `codex/applications-testing` from the repository and use JDK17 or21.
2. From the repository root start `java -jar engine/uniplace-engine.jar` (default port8081). The Engine is stateless; no Portal seed/reset or Settings changes are required.
3. Send the following JSON to `POST http://127.0.0.1:8081/api/v1/eligibility` with `Content-Type: application/json`. Use each request independently:

Request 1:
```json
{
  "gpa": 3.0,
  "creditsCompleted": 60,
  "standing": "GOOD",
  "priorInternships": 0,
  "minGpa": 2.0,
  "minCredits": 45,
  "asOf": "2026-11-14",
  "documents": [
    {
      "type": "CV",
      "sizeBytes": 100000,
      "mimeType": "application/pdf"
    },
    {
      "type": "TRANSCRIPT",
      "sizeBytes": 200000,
      "mimeType": "application/pdf",
      "issueDate": "2026-05-19"
    }
  ]
}
```
Observed HTTP 200:
```json
{
  "eligible": false,
  "reasons": [
    "Transcript issued on 2026-05-19 is not valid on 2026-11-14"
  ]
}
```

Request 2:
```json
{
  "gpa": 3.0,
  "creditsCompleted": 60,
  "standing": "GOOD",
  "priorInternships": 0,
  "minGpa": 2.0,
  "minCredits": 45,
  "asOf": "2026-11-14",
  "documents": [
    {
      "type": "CV",
      "sizeBytes": 100000,
      "mimeType": "application/pdf"
    },
    {
      "type": "TRANSCRIPT",
      "sizeBytes": 200000,
      "mimeType": "application/pdf",
      "issueDate": "2026-05-18"
    }
  ]
}
```
Observed HTTP 200:
```json
{
  "eligible": false,
  "reasons": [
    "Transcript issued on 2026-05-18 is not valid on 2026-11-14"
  ]
}
```


**Expected result:** Day180 valid; day181 invalid

**Actual result:** AssertionError: True != False : {'eligible': False, 'reasons': ['Transcript issued on 2026-05-19 is not valid on 2026-11-14']}

**Severity:** Major (proposed, subject to instructor confirmation)
**Priority:** P2
**Category:** functional
**Environment:** macOS arm64; Temurin17.0.21+9; vendor source commit7fe7e2d; supplied Engine1.0.0 where used. API/JUnit/MockMvc reproduction does not require a browser or AI provider.

**Evidence:**
- Raw request/response evidence: [engine-results.json](https://github.com/meraaasuleiman-svg/uniplace/blob/codex/applications-testing/tests/evidence/applications/engine-results.json) (find `TC-ENG-004`).
- Executable contract check: [test_applications_engine.py](https://github.com/meraaasuleiman-svg/uniplace/blob/codex/applications-testing/tests/api/test_applications_engine.py).
- Full suite command: `python3 tests/api/test_applications_engine.py` after starting the Engine.

**Discovered by:** meraaasuleiman-svg, through the linked requirement tests.
**Technique that found it:** Date boundary.
**Verification:** Reproduced by the documented automated test. Independent teammate verification remains pending; no manual browser reproduction is claimed.

**Root-cause analysis:** Engine source is unavailable. The response rejects a transcript issued179 elapsed days before asOf, which is day180 inclusively.
**Recommended fix:** Implement validity for elapsed days0 through179 and test day1,180,181 and future issue dates.

Tracking case: `TC-ENG-004`

# Engine rejects GPA equal to the posting minimum

GitHub: [#16](https://github.com/meraaasuleiman-svg/uniplace/issues/16)

**Requirement violated:** APP-04; /eligibility contract

**Description:** Engine rejects GPA equal to the posting minimum. 

**Preconditions / test data:** Valid CV/transcript; GPA2.00=minGpa2.00, credits45=minCredits45.

**Steps to reproduce** (fresh isolated state):
1. Check out `codex/applications-testing` from the repository and use JDK17 or21.
2. From the repository root start `java -jar engine/uniplace-engine.jar` (default port8081). The Engine is stateless; no Portal seed/reset or Settings changes are required.
3. Send the following JSON to `POST http://127.0.0.1:8081/api/v1/eligibility` with `Content-Type: application/json`. Use each request independently:

Request 1:
```json
{
  "gpa": 2.0,
  "creditsCompleted": 45,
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
      "issueDate": "2026-10-15"
    }
  ]
}
```
Observed HTTP 200:
```json
{
  "eligible": false,
  "reasons": [
    "GPA 2.0 is below the minimum 2.0"
  ]
}
```


**Expected result:** eligible=true and empty reasons

**Actual result:** AssertionError: False is not true

**Severity:** Major (proposed, subject to instructor confirmation)
**Priority:** P1
**Category:** functional
**Environment:** macOS arm64; Temurin17.0.21+9; vendor source commit7fe7e2d; supplied Engine1.0.0 where used. API/JUnit/MockMvc reproduction does not require a browser or AI provider.

**Evidence:**
- Raw request/response evidence: [engine-results.json](https://github.com/meraaasuleiman-svg/uniplace/blob/codex/applications-testing/tests/evidence/applications/engine-results.json) (find `TC-ENG-002`).
- Executable contract check: [test_applications_engine.py](https://github.com/meraaasuleiman-svg/uniplace/blob/codex/applications-testing/tests/api/test_applications_engine.py).
- Full suite command: `python3 tests/api/test_applications_engine.py` after starting the Engine.

**Discovered by:** meraaasuleiman-svg, through the linked requirement tests.
**Technique that found it:** Inclusive thresholds.
**Verification:** Reproduced by the documented automated test. Independent teammate verification remains pending; no manual browser reproduction is claimed.

**Root-cause analysis:** Engine source is unavailable. Observed: GPA2.0/minGpa2.0 is reported below the minimum; this establishes an inclusive-boundary violation.
**Recommended fix:** Use an inclusive GPA minimum comparison; retain equal/below/above contract tests.

Tracking case: `TC-ENG-002`

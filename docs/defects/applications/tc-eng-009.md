# Engine skill matching does not ignore case and surrounding spaces

GitHub: [#19](https://github.com/meraaasuleiman-svg/uniplace/issues/19)

**Requirement violated:** APP-04; /match contract

**Description:** Engine skill matching does not ignore case and surrounding spaces. 

**Preconditions / test data:** Student skills java with spaces and GIT; required Java; nice git.

**Steps to reproduce** (fresh isolated state):
1. Check out `codex/applications-testing` from the repository and use JDK17 or21.
2. From the repository root start `java -jar engine/uniplace-engine.jar` (default port8081). The Engine is stateless; no Portal seed/reset or Settings changes are required.
3. Send the following JSON to `POST http://127.0.0.1:8081/api/v1/match` with `Content-Type: application/json`. Use each request independently:

Request 1:
```json
{
  "studentSkills": [
    " java ",
    " GIT"
  ],
  "requiredSkills": [
    "Java"
  ],
  "niceToHaveSkills": [
    "git"
  ]
}
```
Observed HTTP 200:
```json
{
  "score": 0,
  "matchedRequired": [],
  "missingRequired": [
    "Java"
  ],
  "matchedNiceToHave": []
}
```


**Expected result:** Score100, no missing required skill

**Actual result:** AssertionError: 100 != 0

**Severity:** Major (proposed, subject to instructor confirmation)
**Priority:** P2
**Category:** functional
**Environment:** macOS arm64; Temurin17.0.21+9; vendor source commit7fe7e2d; supplied Engine1.0.0 where used. API/JUnit/MockMvc reproduction does not require a browser or AI provider.

**Evidence:**
- Raw request/response evidence: [engine-results.json](https://github.com/meraaasuleiman-svg/uniplace/blob/codex/applications-testing/tests/evidence/applications/engine-results.json) (find `TC-ENG-009`).
- Executable contract check: [test_applications_engine.py](https://github.com/meraaasuleiman-svg/uniplace/blob/codex/applications-testing/tests/api/test_applications_engine.py).
- Full suite command: `python3 tests/api/test_applications_engine.py` after starting the Engine.

**Discovered by:** meraaasuleiman-svg, through the linked requirement tests.
**Technique that found it:** Metamorphic normalization.
**Verification:** Reproduced by the documented automated test. Independent teammate verification remains pending; no manual browser reproduction is claimed.

**Root-cause analysis:** Engine source is unavailable. Semantically equivalent skills with case/space variations return score0 and missing Java.
**Recommended fix:** Normalize both student and posting skills consistently before comparison.

Tracking case: `TC-ENG-009`

# Engine awards 30 extra points when no nice-to-have skills exist

GitHub: [#20](https://github.com/meraaasuleiman-svg/uniplace/issues/20)

**Requirement violated:** APP-04; /match contract

**Description:** Engine awards 30 extra points when no nice-to-have skills exist. 

**Preconditions / test data:** Student Java; required Java; nice list empty.

**Steps to reproduce** (fresh isolated state):
1. Check out `codex/applications-testing` from the repository and use JDK17 or21.
2. From the repository root start `java -jar engine/uniplace-engine.jar` (default port8081). The Engine is stateless; no Portal seed/reset or Settings changes are required.
3. Send the following JSON to `POST http://127.0.0.1:8081/api/v1/match` with `Content-Type: application/json`. Use each request independently:

Request 1:
```json
{
  "studentSkills": [
    "Java"
  ],
  "requiredSkills": [
    "Java"
  ],
  "niceToHaveSkills": []
}
```
Observed HTTP 200:
```json
{
  "score": 100,
  "matchedRequired": [
    "Java"
  ],
  "missingRequired": [],
  "matchedNiceToHave": []
}
```


**Expected result:** Score70; empty nice list contributes0

**Actual result:** AssertionError: 70 != 100

**Severity:** Major (proposed, subject to instructor confirmation)
**Priority:** P1
**Category:** functional
**Environment:** macOS arm64; Temurin17.0.21+9; vendor source commit7fe7e2d; supplied Engine1.0.0 where used. API/JUnit/MockMvc reproduction does not require a browser or AI provider.

**Evidence:**
- Raw request/response evidence: [engine-results.json](https://github.com/meraaasuleiman-svg/uniplace/blob/codex/applications-testing/tests/evidence/applications/engine-results.json) (find `TC-ENG-010`).
- Executable contract check: [test_applications_engine.py](https://github.com/meraaasuleiman-svg/uniplace/blob/codex/applications-testing/tests/api/test_applications_engine.py).
- Full suite command: `python3 tests/api/test_applications_engine.py` after starting the Engine.

**Discovered by:** meraaasuleiman-svg, through the linked requirement tests.
**Technique that found it:** Empty optional partition.
**Verification:** Reproduced by the documented automated test. Independent teammate verification remains pending; no manual browser reproduction is claimed.

**Root-cause analysis:** Engine source is unavailable. Full required match plus empty nice list returns100, whereas the contract yields70.
**Recommended fix:** Make the empty nice-to-have contribution zero, retaining the70/30 formula.

Tracking case: `TC-ENG-010`

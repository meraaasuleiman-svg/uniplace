
# AI usage log

One entry per meaningful use.

| Date | Member | Tool and model | Purpose | Prompt summary | Kept | Modified (how) | Rejected (why) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 2026-11-11 | meraaasuleiman-svg | Codex (model not recorded) | Set up the team GitHub repository | Read the assignment, create a private repository, and invite teammates | Preserved vendor Initial import; added contents: read to the label workflow after checkout failed | Added explicit read permission for checkout in a private repository; verified against the failed Actions run | No generated test or defect claims used |
| 27 Nov 2026 | Afifa Sadiya | ChatGPT – GPT-6 | Interviews module testing and documentation | Assistance with test-case design, boundary value analysis, test result documentation, and requirement traceability. | Test-case structure, testing explanations, and documentation guidance. | Verified test data and actual results against API execution. Updated issue references using the confirmed GitHub issues. | Suggestions that did not match the project requirements or actual test results. |

## Reflection

AI helped me organise the Interviews module test cases, understand testing techniques, and document the test results. I used it to review boundary value analysis, equivalence partitioning, decision table testing, and state transition testing.

I independently ran the manual API tests and the automated InterviewServiceTest. I checked the actual results before documenting the three confirmed defects and creating their GitHub issues.

I learned that AI can support test design and documentation, but its suggestions and outputs must be verified against the project requirements and actual test execution. I remain responsible for the accuracy of my testing work.

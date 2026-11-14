# AI usage log

One entry per meaningful use.

| Date | Member | Tool and model | Purpose | Prompt summary | Kept | Modified (how) | Rejected (why) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 2026-11-11 | meraaasuleiman-svg | Codex (model not recorded) | Set up the team GitHub repository | Read the assignment, create a private repository, and invite teammates | Preserved vendor Initial import; added contents: read to the label workflow after checkout failed | Added explicit read permission for checkout in a private repository; verified against the failed Actions run | No generated test or defect claims used |
| 2026-11-14 | meraaasuleiman-svg | Codex (model not recorded) | Plan the team allocation and complete the Applications work package | Divide the four-member workload, implement Applications test cases and automation, prepare strategy/report content, and create GitHub issues | Risk-based strategy; 25 Portal case designs (27 executions); 16 Engine API cases; test code, captured results, root-cause recommendations, report/presentation notes and issue reports | Used the actual requirement IDs and authoritative API contract as oracles; kept vendor production code unchanged; executed on Temurin 17 with isolated H2/WireMock and the supplied Engine; distinguished assertion failures from a timeout; left independent teammate verification pending | Rejected treating the vendor's passing tests as compliance proof; did not file the 500-candidate timeout as a confirmed defect; did not claim human reproduction or invent issue numbers |

## Reflection

The generated test ideas were checked against the specification, source data flow and actual execution. All 147 vendor tests passed, while new requirement-based checks exposed failures the vendor suite accepts or omits. Some vendor assertions encode incorrect behaviour (for example the probation limit and counting withdrawn applications); agreement with them would hide defects. Engine source was not inspected: API request/response evidence supports the Engine findings, and internal causes remain hypotheses. The API 500-candidate case timed out and was kept Blocked rather than turned into a business-rule claim. Mera and a teammate must understand and independently reproduce the submitted findings before final team submission; this log does not claim that has happened.

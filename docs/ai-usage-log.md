# AI usage log

One entry per meaningful use.

| Date | Member | Tool and model | Purpose | Prompt summary | Kept | Modified (how) | Rejected (why) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 27 Nov 2026 | Afifa Sadiya | ChatGPT – GPT-6 | Interviews module testing and documentation | Assistance with test-case design, boundary value analysis, test result documentation, and requirement traceability. | Test-case structure, testing explanations, and documentation guidance. | Verified test data and actual results against API execution. Updated issue references using the confirmed GitHub issues. | Suggestions that did not match the project requirements or actual test results. |
| 2026-11-14 | meraaasuleiman-svg | Codex (model not recorded) | Plan the team allocation and complete the Applications work package | Divide the four-member workload, implement Applications test cases and automation, prepare strategy/report content, and create GitHub issues | Risk-based strategy; 25 Portal case designs (27 executions); 16 Engine API cases; test code, captured results, root-cause recommendations, report/presentation notes and issue reports | Used the actual requirement IDs and authoritative API contract as oracles; kept vendor production code unchanged; executed on Temurin 17 with isolated H2/WireMock and the supplied Engine; distinguished assertion failures from a timeout; left independent teammate verification pending | Rejected treating the vendor's passing tests as compliance proof; did not file the 500-candidate timeout as a confirmed defect; did not claim human reproduction or invent issue numbers |
| 2026-11-28 | meraaasuleiman-svg | Codex (model not recorded) | Extend Applications black-box evidence | Run functional checks against the live local Portal and supplied Engine | Eight recorded checks and a Q3 report paragraph | Used isolated demo data and compared returned pages and application counts with requirement expectations | Kept the two repeated defects under existing issues #12 and #13 |
| 2026-11-28 | meraaasuleiman-svg | Codex (model not recorded) | Check concurrent submission and recruiter filters | Run both black-box checks and add the outcomes to the report notes | One APP-05 failure and one APP-10/USA-07 pass | Used isolated demo data, checked stored application states and compared page IDs | Kept the concurrent result separate from the earlier sequential retry |
| 2026-11-29 | Areej | Claude (Sonnet 5.5) | Offers & Allowance test design and script | Asked for help to design the /allowance test cases and write the API test script | Test case ideas and the script tests/api/test_allowance.py | Ran the script and manual requests myself, checked results against engine/openapi.yaml, fixed the severity labels | Did not use anything I had not run myself |
| 2026-11-29 | meraaasuleiman-svg | Codex (GPT-6.2 Sol) | Rerun JUnit and review rubric alignment | Execute Applications JUnit tests and compare the draft with the Exemplary criteria | Fresh Surefire counts, JaCoCo counters, Q3 notes, and a rubric review | Checked the attached rubric and draft, ran on Java 17 from a clean build, and separated targeted results from the previous full run | Excluded unverified grading claims and kept coverage scoped to the selected run |
| 2026-11-29 | meraaasuleiman-svg | Codex | Consolidate and verify final report | Check the rubric and current tracker, add missing tests, and revise the report | Four source-informed placement checks, scripted Interviews rerun, repeated simulated Assistant evaluation, shared coverage and issue reconciliation | Compared against Requirements, OpenAPI, Surefire, JaCoCo and the GitHub snapshot | Kept local findings and specification observations separate from filed issues and did not claim real-model or teammate verification |
| 2026-11-29 | meraaasuleiman-svg | Claude Fable 5.2 | Review the report against the rubric | Identify repository and report evidence gaps | Repository checklist, traceability and requirements review ideas | Verified GitHub status and rerun evidence before applying recommendations | Left unverified claims and historical model identifiers unchanged |
| 2026-11-29 | meraaasuleiman-svg | Codex (GPT-6.2 Sol) | Reconcile Applications PR with main | Integrate the local test evidence and address the repository review | Unified case matrix, preserved team AI entries and documented test commands | Cross-checked case and issue identifiers against the existing evidence | Kept pending findings separate from filed defects |
| 2026-11-30 | meraaasuleiman-svg | Claude Fable 5.2 and Codex (GPT-6.2 Sol) | Reconcile report, tracker and test evidence | Review rubric gaps and verify corrections | Issue updates, vendor-only coverage, REL-02 assertions, and full simulated corpus evaluation | Checked issue records and the merged PR, reran tests, and measured against the written requirement and reference bands | Excluded unverified security reproduction, real-provider claims, and a MAINT-01 coverage defect because the vendor suite met its threshold |
| 2026-11-30 | meraaasuleiman-svg | Codex | Verify ranking latency | Rerun PERF-02 with a longer timeout and four candidate counts | Local benchmark, measurements and report update | Counted full ranked responses and recorded the separate cutoff mismatch without discarding its timing | No percentile inferred from a timeout and no claim about the Engine internals |

## Reflections

### Mera — Applications

The generated test ideas were checked against the specification, source data flow and actual execution. All 147 vendor tests passed, while new requirement-based checks exposed failures the vendor suite accepts or omits. Some vendor assertions encode incorrect behaviour (for example the probation limit and counting withdrawn applications); agreement with them would hide defects.

Engine source was not inspected: API request/response evidence supports the Engine findings, and internal causes remain hypotheses. The API 500-candidate case timed out and was kept Blocked rather than turned into a business-rule claim.

Mera and a teammate must understand and independently reproduce the submitted findings before final team submission; this log does not claim that has happened.

### Afifa Sadiya — Interviews

AI helped me organise the Interviews module test cases, understand testing techniques, and document the test results. I used it to review boundary value analysis, equivalence partitioning, decision table testing, and state transition testing.

I independently ran the manual API tests and the automated `InterviewServiceTest`. I checked the actual results before documenting the three confirmed defects and creating their GitHub issues.

I learned that AI can support test design and documentation, but its suggestions and outputs must be verified against the project requirements and actual test execution. I remain responsible for the accuracy of my testing work.

### Areej — Offers & Allowance

AI helped me design the Offers & Allowance test cases and prepare the API test script. I used it to review boundary value analysis, equivalence partitioning and decision table testing.

I ran the script and the manual API requests myself and checked the actual results before creating the GitHub issues #32 to #35. I also ran the automated `OfferServiceTest` and checked its coverage.

I learned that AI can help with test design, but its suggestions must be checked against the project requirements and my own test results. I remain responsible for the accuracy of my testing work.
## 30 November rubric follow-up

Mera used Codex to check Claude’s rubric feedback against the repository, add tests for prompt content and scheduling validation, and measure Engine latency. The team retained the captured JUnit and HTTP outputs. The review initially treated the Portal workflow as the only workflow; inspection confirmed a separate Engine workflow. The ranking warm-up timeout was recorded without inferring a percentile. The prompt checks used fictional data and called no external provider.

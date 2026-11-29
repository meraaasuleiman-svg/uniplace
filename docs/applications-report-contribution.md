# Applications report contribution — Mera

14 November 2026. Prepared material for the team's report; integrate it with the other members' results and final verified issue totals. It is not the final team report or an individual statement.

## Q1. How we understood the system

The architecture was traced from the supplied requirements, Portal source and Engine API contract. Browser requests enter Spring MVC controllers protected by Spring Security. Application business operations pass into transactional services, then Spring Data JPA repositories and H2. The Portal owns identities, postings, application records, lifecycle state, notifications and audit data. The Engine holds no placement records: the Portal sends the academic/document values, skills, candidates, dates and settings needed for each calculation.

For submission, `ApplicationController.apply` delegates to `ApplicationService.submit`. The service checks the student role, posting acceptance, letter length, previous applications and active limits. `EngineRequestMapper` constructs eligibility input; `EngineClient` calls the Engine. Eligible submissions obtain a score through `MatchScoreService`, are saved as SUBMITTED and generate notifications. Ranking follows a separate path through `RankingService` and the Engine's rank endpoint. Reads must be checked separately from mutations: an ownership guard on withdrawal does not establish that the application detail route checks ownership.

This decomposition drove the tests. Service/H2 integration isolates counts, transitions and persistence. Mapping and cache tests isolate the values crossing component boundaries. WireMock supplies a controlled Engine failure. MockMvc exercises the application's HTTP routes and security. Separate black-box HTTP tests execute the supplied Engine JAR using independent expectations from `engine/openapi.yaml`; the JAR was not decompiled. No real-browser exploration or manual human reproduction is claimed by these automated results.

## Q2. Process, risks and decisions

The primary modules are Applications, Interviews, and Offers/allowance. AI Assistant is a fourth, additional testing area. Mera owns Applications and coordinates the strategy/Git workflow; the other members own their respective test areas and coordination tasks. Each member remains responsible for test design, execution, defects, root-cause analysis and presentation of their own work.

Risk priority is highest for disclosure of another student's application, incorrect eligibility, unfair scores/rankings, and invalid lifecycle changes. The strategy combines boundary values, state partitions/transitions, decision tables, role/ownership negatives and white-box branch/data-flow analysis. Non-functional checks include CSRF, access control, Engine failure handling, refusal messages and preserving submitted input. Whole-system performance measurement and full browser journeys remain team follow-up work.

Work is on `codex/applications-testing`, preserving the vendor Initial import and production implementation. Test IDs link requirements to expected behaviour, executable methods and evidence. Tests intentionally retain strict failing assertions. The vendor suite was run alongside the new tests; the Maven failure-ignore option was used only to obtain coverage after failures. Test counts came from Surefire XML, not the misleading BUILD SUCCESS line produced with that option. CI runs Portal tests and a separate Engine suite and uploads reports even on failures.

Results were classified as Pass, Fail or Blocked. One Engine boundary check timed out; it was not converted into a defect issue. Issue reports include fresh isolated fixtures or stateless API requests, exact expected/actual behaviour and evidence. GitHub issue severities are proposed, pending instructor confirmation. Independent teammate reproduction is still pending. Full strategy: [test-strategy.md](test-strategy.md).

## Q3. Applications test design and execution

There are 25 Portal case designs with 27 JUnit executions because the inclusive/exclusive letter cases each exercise two values. The Engine has 16 test methods, several with subcases. Supporting requirements cover student documents, company state, posting deadlines, access control, reliability and usability where they affect Applications. Every case is listed in [test-cases.md](test-cases.md); commands are in [tests/README.md](../tests/README.md).

| Suite | Level | Executed | Passed | Failed | Blocked/errors |
| --- | --- | --- | --- | --- | --- |
| Unchanged vendor tests | Existing Portal unit/integration | 147 | 147 | 0 | 0 |
| New Applications Portal checks | Component, service/H2 and HTTP integration | 27 | 12 | 15 | 0 |
| Applications Engine checks | Black-box API | 16 methods | 8 | 7 methods | 1 method |
| Running Portal with supplied Engine | End-to-end black-box HTTP | 10 | 7 | 3 | 0 |

The live Portal checks used the supplied JARs on macOS arm64 with Temurin Java 25 and a freshly seeded demo database. The simultaneous submission check failed APP-05 when two identical submissions created two SUBMITTED records. The recruiter filter and pagination check retained both filters and returned 40 distinct matching records across two pages. The other two failures repeated Issues #12 and #13. See [execution notes and evidence](applications-portal-black-box.md).

The Engine reports eight assertion failures across seven failed methods because the invalid-GPA method has two failing subcases. The 500-candidate boundary timed out after 15 seconds; the 501-candidate validation response passed. Counts must distinguish methods, parameterized executions and individual assertions. The combined Portal run has 174 executions: 159 pass and 15 fail, with no errors or skips.

Combined-run JaCoCo service-package coverage is **769/1,037 lines = 74.16%**, and **274/511 branches = 53.62%**. The LINE value exceeds MAINT-01's 70% threshold for this combined run. This is not a measurement of the vendor suite alone and does not prove the tested rules are correct. Baseline vendor pass results coexist with multiple specification violations. Coverage source: `portal/target/site/jacoco/jacoco.xml`, extracted into [summary.json](../tests/evidence/applications/summary.json).

Environment: macOS arm64, Temurin JDK 17.0.21+9; supplied Engine 1.0.0 on local port18081; Python 3 standard library client. No browser, external AI provider, SMTP server or real personal data was required. Request dates in Engine tests are fixed test data; Portal deadline tests derive today from the configured Qatar clock. Exact test hashes and report timestamps are in the saved summary.

### JUnit rerun on 29 November 2026

A clean build of commit `aa7b74c` used Temurin 17.0.21.1 and Maven 3.9.16. The targeted run executed 26 new Applications checks. Twelve passed and 14 recorded assertion failures, with no execution errors or skips. The run omitted TC-APP-019, so the earlier full run's 27-execution total remains a separate result. All 51 selected existing Applications and Engine-client checks passed. The five existing InterviewServiceTest checks also passed, giving a targeted total of 82 executions, 68 passed and 14 failed.

| New Applications JUnit suite | Executed | Passed | Assertion failures |
| --- | ---: | ---: | ---: |
| Service and component requirements | 22 | 11 | 11 |
| Engine failure handling | 1 | 0 | 1 |
| Selected Portal HTTP checks | 3 | 1 | 2 |

The clean targeted run recorded ApplicationService at 90/124 lines (72.6%) and 29/58 branches (50.0%), and RankingService at 26/27 lines (96.3%) and 8/10 branches (80.0%). InterviewService measured 57/64 lines (89.1%), 305/347 instructions (87.9%) and 21/34 branches (61.8%). There was no JaCoCo class-mismatch warning. The service package as a whole reached 346/1,037 lines (33.4%) in this targeted run. The earlier 74.16% result came from the broader combined suite.

Run from `portal` with JDK 17:

```bash
bash ./mvnw -B '-Dtest=ApplicationsRequirementsTest,ApplicationsEngineFailureTest,ApplicationsWebRequirementsTest#TC_APP_020*+TC_APP_021*+TC_APP_022*,ApplicationServiceTest,ApplicationStateMachineTest,RankingServiceTest,EngineRequestMapperTest,EngineClientTest,MatchScoreServiceTest,InterviewServiceTest' -Dmaven.test.failure.ignore=true clean test
```

The failure-ignore option allowed JaCoCo to run after the failed assertions. Use Surefire for test outcomes. See the [rerun results and coverage counters](../tests/evidence/applications/junit-rerun-2026-11-29.json).

## Q4. Findings

The run supports 15 distinct Portal findings and seven Engine findings, listed in [the Applications defect reports](defects/applications/). All22 reports are published as issues #1–#22. Exact links, counts and labels are in [applications-issue-index.md](applications-issue-index.md), `tests/evidence/applications/published-issues.json` and the case matrix. Proposed severity totals are2 Critical,18 Major and2 Minor. These are reported findings, not a claim that the instructor has validated them or that teammates have independently reproduced them. The separate 500-candidate timeout is excluded.

Highest-priority examples are the direct cross-student application read (USR-05/SEC-05), eligibility failure becoming eligible (REL-01), accepted applications becoming withdrawn (APP-06/08), using a default GPA instead of the posting's minimum, and a cached match score being reused for different student skills. Engine findings include inclusive GPA/transcript boundaries, input-domain validation, skill normalization, the empty-nice-list score, GPA ranking and an oversized aboveCut list. Ordering and aboveCut are separate observable rules and are reported separately, avoiding duplicate counts for the same symptom.

## Q5. Root causes and recommended changes

| Group | Evidence / case IDs | Underlying cause or supported hypothesis | Recommendation |
| --- | --- | --- | --- |
| Incorrect state predicates and boundaries | APP-003/004/005/008/009/011/023 | String-to-enum comparison, terminal states counted as active, direct mutation bypassing the state machine, and inclusive boundaries implemented exclusively | Use explicit enum/state sets, centralize allowed transitions, and test below/equal/above boundaries and suspended states |
| Incomplete data crossing component boundaries | APP-012/013/014 | Mapper omits internship count or uses the wrong GPA source; ranking supplies total rather than remaining seats | Construct requests from the actual domain record; assert every decision input and remaining-capacity value |
| Missing isolation and authorization | APP-019/025 | Application read skips the available ownership guard; cache key ignores student skills | Check ownership before rendering every direct read; include all score-dependent inputs in cache keys |
| Fail-open integration | APP-018 | Eligibility transport failure is converted into success | Refuse the business operation clearly on dependency failure; test503, timeout and malformed responses |
| Incomplete refusal handling | APP-020/021 | Controller loses the submitted letter and replaces the specific rule with a generic message | Preserve form state on all refusal branches and expose a specific safe reason |
| Engine contract violations | ENG-002/004/007/009/010/012/013 | API evidence shows boundary, validation, normalization, scoring and ranking failures; internal implementation is unavailable | Add independent API contract tests and oracles; correct observed outcomes; request developer investigation without inventing internal causes |

The likely testing-process weakness is supported by specific vendor assertions: `probationStudentUsesStandardLimit` expects5 and `withdrawnApplicationsRemainInHistoryCount` counts withdrawn history as active; `engineUnavailableDegradesGracefully` expects eligible=true after503. These assertions contradict APP-02 and REL-01. Their presence explains why a green vendor suite can preserve incorrect behaviour; it does not establish the developers' intentions. Review test oracles against the specification rather than making new tests agree with the implementation.

## AI use and remaining verification

Assistance used for planning, code inspection, test generation, execution analysis, documentation and issue preparation is recorded in [ai-usage-log.md](ai-usage-log.md). Expected outcomes were checked against the supplied requirements/API contract, and findings were checked against actual execution. An inconclusive timeout was kept Blocked. Before final submission, Mera must understand the tests, reproduce the chosen demonstrations with a teammate and update the evidence/issue verification status. No confidential individual statement or peer evaluation has been written on a member's behalf.

# UniPlace test strategy

Version 1 — 14 November 2026. Prepared with AI assistance for team review at M1; this document does not claim that an M1 presentation has happened. Exact milestone dates and submission times must be checked on D2L.

## Risks and scope

The team acts as the university's acceptance QA group. The oracle is Project-Requirements, supplemented by `engine/openapi.yaml`, the authoritative Engine contract. Vendor code and passing vendor tests are evidence about implementation, not the expected behaviour. Contradictions or unmeasurable requirements are logged separately with the relevant quotations rather than resolved by silently choosing a favourable interpretation.

| Risk | Impact | Test priority and response |
| --- | --- | --- |
| A student or recruiter accesses another person's application | Private fictional placement records exposed; broken role boundaries | P1: direct HTTP requests as different users; positive ownership and negative cross-user checks |
| Invalid application accepted or a valid student blocked | Unfair access to placements | P1: active limits, academic standing, reapplication, deadline and letter boundaries; Portal-to-Engine request checks |
| Incorrect ranking or scores | Candidates shortlisted unfairly | P1: independent score calculations, GPA/time tie breakers, remaining-seat markers, cache isolation |
| Invalid interview or overlapping bookings | Missed interviews and conflicting commitments | P1: INT owner tests calendar/time boundaries and both participants' conflicts |
| Invalid acceptance or allowance | Oversubscribed seats, inconsistent application states, financial errors | P1: OFF owner tests acceptance concurrency, expiry and independent allowance calculations |
| Engine unavailable or malformed reply | Fail-open eligibility or misleading results | P1: controlled HTTP failures and clear refusal; never substitute eligibility success |
| AI output is unsafe, unstable or unavailable | Misleading feedback or blocked applications | P2: AI owner repeats evaluations, checks privacy, structure, injection and failure handling |
| Slow or unbounded lists | Unusable service under volume | P2: pagination checks and measured load tests, recording machine and dataset |

In scope: Portal source and vendor suite, public Engine API behaviour without decompiling the JAR, integration between them, functional and relevant security/reliability/usability/performance properties. Supplementary coverage includes Users, Students, Postings, Companies, Notifications and Settings where they affect the primary flows. Use fictional fixtures only. No external systems or other teams' work are tested.

## Primary modules (three) and why

1. **Applications (APP), Mera:** the core entry point to placements and the largest connection between eligibility, match scores, application state and ranking.
2. **Interviews (INT), afifasadiya:** calendar boundaries, state changes and participant conflicts create high coordination risk.
3. **Offers and allowance (OFF), areej-28:** accepted seats, expiry and financial calculations have high business impact.

**Additional area: AI Assistant (AI), AmaniB18.** This gives the fourth member a substantive testing area and supports repeated evaluation required for the AI evidence. Each primary module needs at least ten designed cases covering functional and non-functional requirements with black-box and white-box techniques. AI cases are additional, not a substitute for INT or OFF cases.

## System model and testing levels

Browser forms and routes → Spring MVC controllers and Spring Security → transactional services → Spring Data JPA → H2 database. Portal services build JSON through `EngineRequestMapper` and call the stateless Engine through `EngineClient`. `MatchScoreService` caches match results. The Engine supplies eligibility, matching, ranking, slot validation and allowance. AI provider calls and their validation/cache are a separate path; simulated mode is available without a key.

For Applications, inspect `ApplicationController`, `ApplicationService`, `ApplicationStateMachine`, `RankingService`, `AccessGuard`, `EngineRequestMapper`, `EngineClient` and `MatchScoreService`. Trace the submission from student role checks through posting eligibility, letter validation, duplicate/active limits, Engine requests, persistence and notifications. Trace reads independently of writes: an ownership check on withdrawal does not prove the application page is protected.

| Level | Tool and technique | Reason and expected evidence |
| --- | --- | --- |
| Portal component/unit | JUnit 5, Mockito and WireMock; branch, boundary and error-path testing | Control Engine responses and prove how Portal requests, cache behaviour and refusal paths behave |
| Portal service/database integration | Spring Boot tests with isolated in-memory H2 | Prove persistence, transitions, counts and pagination without relying on unstable demo IDs |
| Portal HTTP integration | MockMvc, real controllers/security/services and H2; role matrix | Exercise direct routes, CSRF, ownership and flash messages rather than only hidden UI links |
| Engine API black-box | Python 3 standard-library HTTP/unittest; boundary values, equivalence partitions and independent calculations | Call the supplied JAR through its public API; preserve exact requests, responses and failure traces |
| End-to-end/manual | Real browser, fresh seeded data and role switching | Team reproduces submitted issues from a fresh start and checks the complete application → interview → offer journey |
| Non-functional | Security negatives, controlled failures, usability checks, later timed/load runs | Match each claim to a requirement and record dataset, machine, duration and percentile calculation |

Applications automation lives in the three `Applications*Test` classes under `portal/src/test` and `tests/api/test_applications_engine.py`. Commands and setup are in `tests/README.md`. Mocked Engine responses in Portal tests do not establish correctness of the real Engine; the separate HTTP suite supplies that evidence. MockMvc is HTTP integration, not a real-browser end-to-end run.

## Test design and evidence rules

Design cases in `docs/test-cases.md` with requirement, preconditions, exact inputs, steps, expected/actual results, status, automation and issue links. Include values immediately below, at and above boundaries; valid and invalid state changes; positive and negative permission checks. Record execution outcomes honestly: Pass, Fail or Blocked. A timeout is an execution error needing investigation, not automatically a confirmed business-rule defect.

Every report uses `.github/ISSUE_TEMPLATE/defect.md`, one root problem per issue, and category/severity/priority labels. Severity follows the assignment: Critical, Major, Minor or Enhancement; priority P1–P3. A second member reproduces the issue from `--reset` or the documented isolated automated fixture before final team submission. Use relative dates in manual steps and include every setting change. Attach logs, assertion output, or request/response evidence; screenshots alone are insufficient. Publish only findings supported by actual execution, state the independent-verification status, and keep unexecuted ideas as drafts. Never invent issue numbers or independent verification.

The minimum is ten valid team defects; discovery targets are planning estimates, not a reason to file invalid reports. Record duplicates and invalid reports with explanations. Link each recommendation to its defect; preserve vendor production code so the target remains reproducible. Any optional fixes belong in a separate, clearly identified change after baseline evidence is saved.

## Team organisation and Git workflow

| Member | Testing ownership | Coordination work |
| --- | --- | --- |
| Mera / meraaasuleiman-svg | Applications; eligibility/match/rank endpoints; related security and reliability | Strategy, Git workflow, architecture and report Q1–Q2 |
| afifasadiya | Interviews; schedule validation | Test-case/requirement matrix and report Q3 assembly |
| areej-28 | Offers/allowance and acceptance | Defect totals and report Q4 assembly |
| AmaniB18 | AI Assistant, repeated evaluations | AI evidence/log coordination and Q5 assembly from everyone's root-cause contributions |

Each member designs and executes cases, writes meaningful automation, discovers and verifies findings, contributes report text and presents their own work. Each writes root causes for their own findings. Coordinators combine contributions rather than doing everyone else's writing. Review effort after the first session and rebalance if one area proves substantially harder.

Clone the private team repository outside synchronised storage. Keep the vendor `Initial import` commit. Work on branches and open small pull requests linked to cases/issues. Reviewer rotation: Mera reviews Afifa, Afifa reviews Areej, Areej reviews Amani, Amani reviews Mera. Each author uses their own account; AI-assisted work is logged as such. Never commit API keys, database/upload folders or the ignored prebuilt Portal JAR.

Run tests before requesting review. CI runs the Portal tests and the additional Applications Engine suite, uploading evidence even on failures. Known defect assertions remain strict and may make CI red; explain their evidence and distinguish them from compilation/setup errors. Do not suppress failures or change expected results to match vendor bugs.

## Milestones and exit criteria

- **M1, strategy:** all members can run and explain the system; primary modules and risk priorities agreed; strategy and designed cases reviewed; instructor feedback recorded.
- **M2, checkpoint:** two or more levels execute from documented commands; first issues independently reproduced; dated AI log underway; remaining gaps assigned.
- **M3, final:** each primary module has at least ten designed cases; suites/results/coverage and ten or more valid defects reconcile; report answers Q1–Q5 plus AI use; report PDF in `docs/final-report.pdf` and D2L; agreed commit tagged `final` before the D2L deadline. Every member submits their own confidential statement to D2L and prepares a live defect demonstration.

The report is at most 15 pages plus appendices. Presentation for four members: about four minutes team content plus two minutes per member, followed by questions. Exact dates/times are on D2L. The instructor collaborator invitation remains pending until the exact username is supplied.

## Changes along the way

| Date | Change | Reason / evidence |
| --- | --- | --- |
| 2026-11-14 | Initial risk-based strategy and four-member allocation documented | Assignment minima, requirement groups, Portal architecture and supplied API contract |
| 2026-11-14 | Added strict requirement-based Portal and real Engine checks | Vendor assertions are not independent oracles; inspected tests explicitly accept several behaviours that contradict the specification |
| 2026-11-14 | Published reproducible automated findings at the user's request; independent teammate verification remains pending | Assignment evidence and AI integrity rules; no human reproduction is claimed |
| 2026-11-29 | Added repeatable scheduling API tests, source-informed service checks for Interviews and Offers, and a bounded simulated Assistant evaluation | The report review found no non-functional designs in the original Interviews and Offers matrices. The service checks cover state preservation when a dependency fails, while direct HTTP still verifies the shipped Engine. The Assistant experiment checks structure, score stability, and reference-band agreement separately. |

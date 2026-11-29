# Mera's Applications work package

Review branch: `codex/applications-testing`. Draft pull request: [#23 — Applications acceptance tests, strategy and defect evidence](https://github.com/meraaasuleiman-svg/uniplace/pull/23). It has not been merged into `main`.

## What is ready

- Risk-based team strategy: [test-strategy.md](test-strategy.md).
- 25 Portal designs and16 Engine designs with requirement links: [test-cases.md](test-cases.md).
- Three requirement-based JUnit classes and a Python Engine API suite; commands: [tests/README.md](../tests/README.md).
- Raw API evidence, portable Portal results and coverage: [tests/evidence/applications](../tests/evidence/applications/).
- Published issue links: [applications-issue-index.md](applications-issue-index.md). Exact reproduction reports, root causes and recommended fixes: [defects/applications](defects/applications/).
- Q1–Q2 draft and Applications results/root-cause contribution: [applications-report-contribution.md](applications-report-contribution.md).
- Accurate AI usage record: [ai-usage-log.md](ai-usage-log.md).

The vendor source has not been fixed or replaced. Tests expose failures on the delivered target. Instructor `vanilson` had read access when checked on 29 November 2026.

## Your next steps

1. Read the report contribution and run the selected JUnit suite and Engine suite. A failing requirement assertion is expected on this vendor build; compare it with the saved expected/actual evidence.
2. Ask Amani (your designated reviewer) to reproduce the highest-priority issues independently. Record the date, tested commit and outcome in issue comments. Do not say this has happened before it has.
3. For a real-browser live demonstration, first reproduce the direct-object access issue on fresh seeded data: sign in as one student, note the URL of an application they own, then sign out and sign in as a different student and open that URL. Expected: access denied with no record disclosure. If seed/application IDs differ, find the URL in that fresh run rather than assuming a numeric ID. Record the actual result. Use only the fictional sample accounts.
4. Combine Afifa's INT and Areej's OFF case matrices/results and Amani's AI evidence without overwriting their work. Every member writes root causes for their own findings. Replace draft report totals with final verified team totals.
5. Check exact D2L milestone dates, prepare the report PDF and final tag as a team, and write your own confidential one-page individual statement. The individual statement must match actual contributions and the AI log.

## Two-minute individual presentation outline

- **0:00–0:20:** "My area was Applications: submission, eligibility, lifecycle rules, scores and ranking. I prioritized unfair decisions and access to another student's records."
- **0:20–0:45:** Explain one boundary case and one white-box data-flow test. Show the requirement → case ID → executable test → issue link.
- **0:45–1:25:** Demonstrate one defect you have independently reproduced. The cross-student application read is a suitable candidate; have the system and the two fictional accounts ready.
- **1:25–1:45:** Explain why it occurs: the detail controller renders a loaded record without calling the available ownership guard. Recommend checking ownership before rendering and adding negative route tests.
- **1:45–2:00:** Show execution evidence: the vendor suite passes while independent requirement checks fail. State the exact saved counts and distinguish line coverage from correctness.

Only use first-person claims you can explain and support from the repository and actual reproduction. Keep issue numbers aligned with the published issue index.

## Questions to practise

1. Why can all147 vendor tests pass while requirement-based tests fail? Explain an incorrect vendor oracle rather than saying simply that coverage is low.
2. Why is the JUnit service suite white-box informed, while the Engine suite is black-box? Name what implementation was visible and what was not inspected.
3. What is the difference between a failed assertion and the blocked500-candidate timeout? Explain why the timeout was not filed as a confirmed defect.
4. Which inputs must a match-score cache key distinguish, and why?
5. Why does MockMvc passing or failing not replace a real-browser demonstration?

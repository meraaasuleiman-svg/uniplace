# Final report validation and follow-up

Evidence gathered on 29 November 2026. The clean Portal run used main at `1499ce6`, the Applications tests at `aa7b74c`, and the two local follow-up test classes. These changes need review before they are available on main.

| Case | Requirement | Test design | Expected | Observed |
| --- | --- | --- | --- | --- |
| INT-TC-18 | REL-01 | Source-informed dependency failure branch | Clear refusal, no interview saved and SHORTLISTED unchanged | Pass |
| INT-TC-19 | INT-01, USA-01 | Source-informed missing-location branch | Location-specific refusal before the Engine call, no interview saved | Pass |
| OFF-TC-26 | OFF-02 | Source-informed sub-day boundary | A configured three-hour window added to 14:15 gives 17:15 | Failed, 00:00. Existing #31 |
| OFF-TC-27 | REL-01 | Source-informed allowance outage branch | Refuse acceptance and preserve OFFERED state and remaining seats | Failed, moved to ACCEPTED and consumed a seat. Pending issue and teammate verification |

Run the four follow-up Portal tests and the simulated Assistant evaluation from `portal` on Java 17:

```bash
bash ./mvnw -B -Dtest=PlacementRequirementsTest,SimulatedAssistantEvaluationTest test
```

Start the Engine from the repository root with `java -jar engine/uniplace-engine.jar`. Run `python3 tests/api/test_interviews.py` and `python3 tests/api/test_allowance.py` from the root. Contract violations return a nonzero exit code. The allowance script is on main in merged PR #36. The Interviews script covers the 13 previously executed API cases. INT-TC-11–13 are Portal service cases. INT-TC-17 remains blocked pending clarification of the holiday contract.

The clean Portal run selected all test classes while omitting one Applications authorization case from the rerun. If the assertions are expected to fail, Maven's failure-ignore option can produce coverage, but the Surefire outcomes remain the source of record. See `tests/evidence/final-report/` for the counts, coverage, API reruns, and AI evaluation data.

## Requirements review observations

- INT-02 and INT-05 / schedule API: the product requirements exclude public holidays and delegate the INT-02 slot validation to the Engine. The API rule list does not say how to determine or reject public holidays. Specify the authoritative calendar, the timezone and which component owns that decision. This is a document-level gap. It is separate from #25–#27 and the blocked holiday runtime case.
- OFF-02 / NOT-04: OFF-02 defines a configurable response window with a 72-hour default. NOT-04 refers to a 48-hour response window when describing the reminder. Revise NOT-04 to use the actual offer deadline and specify when a reminder is due for a configured window of 24 hours or less. This is a specification inconsistency. It is separate from the runtime deadline calculation in #31.
- Issue #24: the tracker cites SEC-06, which governs upload validation. SEC-03 governs exposed technical error details and USA-01 governs the refused-input message. Confirm the corrected requirement in the issue with its owner.

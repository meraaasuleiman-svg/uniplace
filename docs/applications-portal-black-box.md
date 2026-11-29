# Applications black-box checks through the running Portal

On 28 November 2026, eight checks used the real Portal and Engine from the supplied project kit. The run used a fresh demo database on macOS arm64 with Temurin Java 25. The Portal listened on localhost port 18080 and the Engine on port 18081. The HTTP client signed in as the fictional student `student.amal` and followed the Portal's application forms and redirects. The client inspected the returned page and the student's application list. It did not run browser JavaScript.

| Case | Requirement | Check | Expected result | Observed result | Status |
| --- | --- | --- | --- | --- | --- |
| BB-APP-01 | APP-10 | Open My Applications after signing in | The student's seeded applications appear | Four application links appeared | Pass |
| BB-APP-02 | APP-01 | Open Hospital Administration Intern | The closed posting has no application form | No application form appeared | Pass |
| BB-APP-03 | APP-01 | Submit a letter under 100 characters for Supply Chain Intern | No application is created | Redirected to the posting and the application count stayed at four | Pass |
| BB-APP-04 | USA-01 | Inspect the refusal for the same short letter | The response explains the length requirement | The message was “Unable to submit your application. Please check the posting and try again.” See [#13](https://github.com/meraaasuleiman-svg/uniplace/issues/13). | Fail |
| BB-APP-05 | USA-06 | Inspect the form after the same refusal | The submitted letter remains in the form | The letter field was empty. See [#12](https://github.com/meraaasuleiman-svg/uniplace/issues/12). | Fail |
| BB-APP-06 | APP-01, APP-04 | Submit a valid letter for Supply Chain Intern | One SUBMITTED application is created and its match score is shown | Count rose from four to five, and the detail page showed Submitted and a match score | Pass |
| BB-APP-07 | APP-05 | Repeat the same submission sequentially | No duplicate is created | Count stayed at five | Pass |
| BB-APP-08 | APP-08 | Withdraw the newly submitted application as its owner | Its displayed state changes to WITHDRAWN | The detail displayed Withdrawn | Pass |
| BB-APP-09 | APP-05 | Submit the same valid letter for Supply Chain Intern concurrently in two sessions for the same student | Exactly one SUBMITTED record | Count rose from 4 to 6. Both submissions returned different application detail URLs and both records showed Submitted | Fail |
| BB-APP-10 | APP-10, USA-07 | Filter the recruiter list by generated posting and SUBMITTED, then follow Next | Up to 20 matching rows per page, filters retained and no repeated records | Both pages returned 20 matching rows. The Next link and form retained the two filters. All 40 IDs were distinct | Pass |

## Reproduction notes

Start both services with fresh demonstration data. Sign in using the demo account documented in the project README. In this run, Hospital Administration Intern and Supply Chain Intern were postings 11 and 12. Follow the posting titles if IDs differ. For BB-APP-03 through BB-APP-05, send the authenticated apply form with the text “Short demo letter for the application validation check.” Send the form directly over HTTP with its existing session and form token because browser input checks may stop the submission before the server receives it.

For BB-APP-06 and BB-APP-07 use this text in both submissions:

> I am applying for this fictional placement because I want to practise analysing data and presenting practical recommendations to the team. My studies include group assignments, written reports, and working with spreadsheets.

The duplicate check covers a sequential retry. The score check covers the presence of a displayed score. The separate Engine API suite checks the scoring formula. The live Portal run reproduced the symptoms already tracked in Issues #12 and #13, so they do not increase the distinct defect count.

## Follow-up execution

For BB-APP-09, start with fresh seeded data. Before saving another application, use two signed-in sessions for `student.amal` and submit the same valid letter above for Supply Chain Intern. The client released the two form submissions together using a thread barrier. The recorded client dispatches were 0.234 ms apart. The application list grew from four to six. The two successful responses led to `/applications/117` and `/applications/118`, and both records displayed Submitted. This was observed once in the follow-up run.

For BB-APP-10, after the concurrent check, use Coordinator → Tools to generate 99 demo applications. Sign in as `recruiter.dohaenergy`, locate Generated Internship 15, filter Applications by that posting (ID 15 in this run) and SUBMITTED, then follow Next. Compare the posting, state, and application IDs across the two pages. IDs can differ with a different seed or run order.

The recorded outcomes and page IDs are in [the follow-up evidence](../tests/evidence/applications/portal-followup-results.json).

## Report wording for Q3

Ten black-box checks exercised the running Portal over HTTP with the supplied Engine and freshly seeded data. Seven passed and three failed. The Portal rejected an undersized letter but omitted the specific validation reason and cleared the field, matching Issues #13 and #12. Sequential retry produced no duplicate, but two concurrent submissions for the same student and posting created two SUBMITTED records, violating APP-05. Recruiter pagination retained both filters and showed 40 matching, distinct records across two pages. Count these cases separately from the JUnit and Engine API runs.

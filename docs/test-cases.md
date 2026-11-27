# Test design

A spreadsheet `docs/test-cases.xlsx` may replace this file. At least 10 test cases for each of the three primary modules.

## Test case matrix

| Test case ID | Requirement | Module | Level | Technique | Preconditions | Steps | Test data | Expected result | Actual result | Status | Automated test | Issue |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| INT-TC-01 | INT-01 | Interviews | API | Boundary Value Analysis | Engine is running | Send POST request to /schedule/validate | Sunday, 09:00–09:15 (+03:00) | valid: true | Passed – valid 15-minute slot accepted. | Passed | Manual API test | None |
| INT-TC-02 | INT-01 | Interviews | API | Boundary Value Analysis | Engine is running | Send POST request to /schedule/validate | Sunday, 09:00–09:14 (+03:00) | valid: false | Passed – 14-minute slot rejected. | Passed | Manual API test | None |
| INT-TC-03 | INT-01 | Interviews | API | Boundary Value Analysis | Engine is running | Send POST request to /schedule/validate | Sunday, 09:00–11:00 (+03:00) | valid: true | Failed – 120-minute slot was rejected. | Failed | Manual API test | Potential defect – maximum allowed duration is rejected. |
| INT-TC-04 | INT-01 | Interviews | API | Boundary Value Analysis | Engine is running | Send POST request to /schedule/validate | Sunday, 09:00–11:01 (+03:00) | valid: false | Passed – 121-minute slot rejected. | Passed | Manual API test | None |
| INT-TC-05 | INT-02 | Interviews | API | Equivalence Partitioning | Engine is running | Send POST request to /schedule/validate | Monday, 10:00–10:30 (+03:00) | valid: true | Passed – valid Monday slot accepted. | Passed | Manual API test | None |
| INT-TC-06 | INT-02 | Interviews | API | Boundary Value Analysis | Engine is running | Send POST request to /schedule/validate | Monday, 07:30–08:00 (+03:00) | valid: false | Passed – slot starting before 08:00 was rejected. | Passed | Manual API test | None |
| INT-TC-07 | INT-02 | Interviews | API | Boundary Value Analysis | Engine is running | Send POST request to /schedule/validate | Monday, 17:30–18:30 (+03:00) | valid: false | Failed – slot ending at 18:30 was accepted. | Failed | Manual API test | Potential defect – interview ending after 18:00 is accepted. |
| INT-TC-08 | INT-02 | Interviews | API | Boundary Value Analysis | Engine is running | Send POST request to /schedule/validate | Monday, 17:30–18:00 (+03:00) | valid: true | Passed – slot ending exactly at 18:00 accepted. | Passed | Manual API test | None |
| INT-TC-09 | INT-03 | Interviews | API | Decision Table Testing | Existing interview for same recruiter: 10:00–10:30 | Send POST request to /schedule/validate for another interview | Monday, 10:15–10:45 (+03:00) | valid: false | Passed – recruiter overlap detected. | Passed | Manual API test | None |
| INT-TC-10 | INT-03 | Interviews | API | Decision Table Testing | Existing interview for same recruiter: 10:00–10:30 | Send POST request to /schedule/validate for another interview | Monday, 10:30–11:00 (+03:00) | valid: true | Failed – back-to-back recruiter slot was rejected. | Failed | Manual API test | Potential defect – back-to-back interviews are rejected. |
| INT-TC-11 | INT-04 | Interviews | Unit | State Transition Testing | An interview is scheduled | Cancel the scheduled interview | Existing scheduled interview | Application status changes to SHORTLISTED | Passed – application status changed to SHORTLISTED after cancellation. | Passed | `InterviewServiceTest.cancellingReturnsTheApplicationToShortlisted()` | None |
| INT-TC-12 | INT-04 | Interviews | Unit | State Transition Testing | An interview is already scheduled | Submit a reschedule request | One reschedule request | Reschedule request is accepted | Passed – first reschedule request completed successfully without an exception. | Passed | `InterviewServiceTest.onlyOneRescheduleRequest()` | None |
| INT-TC-13 | INT-04 | Interviews | Unit | Negative Testing | One reschedule request has already been submitted | Submit another reschedule request | Second reschedule request | Request is rejected | Passed – second reschedule request was rejected. | Passed | `InterviewServiceTest.onlyOneRescheduleRequest()` | None |
| INT-TC-14 | INT-05 | Interviews | API | Black-box Testing | Engine API is running | Send POST request to /schedule/validate | Valid interview slot, no conflicts (Monday, 09:00–09:30 +03:00) | Response contains valid: true | Passed – valid interview slot accepted with no conflicts. | Passed | Manual API test | None |
| INT-TC-15 | INT-05 | Interviews | API | Black-box Testing | Engine API is running | Send POST request to /schedule/validate | Invalid interview slot outside working hours (Monday, 07:30–08:00 +03:00) | Response contains valid: false | Passed – slot outside working hours was rejected. | Passed | Manual API test | None |
| INT-TC-16 | INT-03 | Interviews | API | Decision Table Testing | Existing interview for same student: 10:00–10:30 | Send POST request to /schedule/validate | Candidate: Monday, 10:15–10:45 (+03:00); studentSlots: 10:00–10:30 (+03:00) | valid: false | Passed – student overlap detected. | Passed | Manual API test | None |
| INT-TC-17 | INT-02 | Interviews | API | Equivalence Partitioning | Engine is running; date is a public holiday | Send POST request to /schedule/validate | Public holiday, 10:00–10:30 | Requirement says public holidays must be rejected; however, the Engine API contract does not define how public holidays are checked. | Not tested | Not Run | Planned | Potential specification/API gap – public holiday handling is undefined. |

## Requirement to test traceability matrix

| Requirement | Test cases | Automated tests | Issues found | Covered? |
| --- | --- | --- | --- | --- |
| INT-01 | INT-TC-01, INT-TC-02, INT-TC-03, INT-TC-04 | Planned | 120-minute maximum duration is rejected. | Partial – API tests executed; the 120-minute boundary failed. |
| INT-02 | INT-TC-05, INT-TC-06, INT-TC-07, INT-TC-08, INT-TC-17 | Planned | Slot ending after 18:00 is accepted; public holiday handling is undefined in the Engine API contract. | Partial – working-hour tests executed; one boundary test failed and public holiday behavior needs clarification. |
| INT-03 | INT-TC-09, INT-TC-10, INT-TC-16 | Planned | Back-to-back recruiter slot is rejected. | Partial – overlap tests executed; the back-to-back case failed. |
| INT-04 | INT-TC-11, INT-TC-12, INT-TC-13 | `InterviewServiceTest.cancellingReturnsTheApplicationToShortlisted()`; `InterviewServiceTest.onlyOneRescheduleRequest()` | None recorded | Yes – cancellation, first reschedule request acceptance, and rejection of a second reschedule request were verified by the existing automated tests. |
| INT-05 | INT-TC-14, INT-TC-15 | Planned | None recorded | Yes – both dedicated API test cases executed manually and passed. Automated API tests remain planned. |

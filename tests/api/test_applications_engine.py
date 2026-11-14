"""Black-box checks of the supplied JAR; Python 3 standard library only.

Run from repository root: python3 tests/api/test_applications_engine.py
Start the Engine first. Override ENGINE_BASE_URL to use another local port.
Raw request/response evidence is written even when assertions fail.
"""
import datetime as dt
import json
import os
from pathlib import Path
import time
import unittest
from urllib.error import HTTPError
from urllib.request import Request, urlopen

BASE = os.environ.get("ENGINE_BASE_URL", "http://127.0.0.1:8081/api/v1").rstrip("/")
RECORDS = []


def call(case, endpoint, body=None):
    req = Request(BASE + endpoint, data=None if body is None else json.dumps(body).encode(),
                  headers={"Content-Type": "application/json"})
    started = time.perf_counter()
    try:
        with urlopen(req, timeout=15) as response:
            status, raw = response.status, response.read().decode()
    except HTTPError as response:
        status, raw = response.code, response.read().decode()
    except OSError as error:
        RECORDS.append({"case": case, "endpoint": endpoint, "request": body,
                        "transport_error": type(error).__name__ + ": " + str(error),
                        "elapsed_ms": round((time.perf_counter() - started) * 1000, 3)})
        raise
    elapsed = (time.perf_counter() - started) * 1000
    try:
        result = json.loads(raw)
    except json.JSONDecodeError:
        result = {"nonJsonResponse": raw}
    RECORDS.append({"case": case, "endpoint": endpoint, "request": body,
                    "http_status": status, "response": result, "elapsed_ms": round(elapsed, 3)})
    return status, result


def eligibility():
    # Fixed dates make transcript-age tests repeatable regardless of today's date.
    return dict(gpa=3.0, creditsCompleted=60, standing="GOOD", priorInternships=0,
                minGpa=2.0, minCredits=45, asOf="2026-11-14", documents=[
                    dict(type="CV", sizeBytes=100000, mimeType="application/pdf"),
                    dict(type="TRANSCRIPT", sizeBytes=200000, mimeType="application/pdf", issueDate="2026-10-15")])


def candidate(i, score=70, gpa=3.0, submitted="2026-11-14T09:00:00+03:00"):
    return dict(applicationId=i, score=score, gpa=gpa, submittedAt=submitted)


class ApplicationsEngineTests(unittest.TestCase):
    def ok(self, case, endpoint, body):
        status, result = call(case, endpoint, body)
        self.assertEqual(200, status, result)
        return result

    def test_TC_ENG_001_health(self):
        status, result = call("TC-ENG-001", "/health")
        self.assertEqual(200, status)
        self.assertEqual("UP", result.get("status"))

    def test_TC_ENG_002_APP_04_thresholds_inclusive(self):
        body = eligibility()
        body.update(gpa=2.0, creditsCompleted=45)
        result = self.ok("TC-ENG-002", "/eligibility", body)
        self.assertTrue(result["eligible"])
        self.assertEqual([], result["reasons"])

    def test_TC_ENG_003_APP_04_all_failed_rules_reported(self):
        body = eligibility()
        body.update(gpa=1.0, creditsCompleted=0, documents=[])
        result = self.ok("TC-ENG-003", "/eligibility", body)
        self.assertFalse(result["eligible"])
        self.assertEqual(4, len(result["reasons"]), result)

    def test_TC_ENG_004_STU_04_transcript_day180_valid_day181_invalid(self):
        for age, expected in [(179, True), (180, False)]:
            with self.subTest(age_in_days=age):
                body = eligibility()
                body["documents"][1]["issueDate"] = (dt.date(2026, 11, 14) - dt.timedelta(days=age)).isoformat()
                result = self.ok("TC-ENG-004", "/eligibility", body)
                self.assertEqual(expected, result["eligible"], result)

    def test_TC_ENG_005_STU_04_document_size_boundaries(self):
        for index, limit in [(0, 2097152), (1, 5242880)]:
            for extra in [0, 1]:
                with self.subTest(document=index, extra=extra):
                    body = eligibility()
                    body["documents"][index]["sizeBytes"] = limit + extra
                    result = self.ok("TC-ENG-005", "/eligibility", body)
                    self.assertEqual(extra == 0, result["eligible"], result)

    def test_TC_ENG_006_APP_04_probation_prior_internships(self):
        for count in [1, 2]:
            with self.subTest(priorInternships=count):
                body = eligibility()
                body.update(standing="PROBATION", priorInternships=count)
                self.assertEqual(count == 1, self.ok("TC-ENG-006", "/eligibility", body)["eligible"])

    def test_TC_ENG_007_REL_02_invalid_gpa(self):
        for value in [-0.01, 4.01]:
            with self.subTest(gpa=value):
                body = eligibility()
                body["gpa"] = value
                status, result = call("TC-ENG-007", "/eligibility", body)
                self.assertEqual(400, status, result)
                self.assertEqual("gpa", result.get("field"))
                self.assertEqual("validation", result.get("error"))

    def test_TC_ENG_008_APP_04_match_weighted_formula(self):
        result = self.ok("TC-ENG-008", "/match", dict(studentSkills=["Java", "Git"],
            requiredSkills=["Java", "SQL"], niceToHaveSkills=["Git"]))
        self.assertEqual(65, result["score"])
        self.assertEqual(["SQL"], result["missingRequired"])

    def test_TC_ENG_009_APP_04_match_normalizes_case_and_spaces(self):
        result = self.ok("TC-ENG-009", "/match", dict(studentSkills=[" java ", " GIT"],
            requiredSkills=["Java"], niceToHaveSkills=["git"]))
        self.assertEqual(100, result["score"])
        self.assertEqual([], result["missingRequired"])

    def test_TC_ENG_010_APP_04_empty_nice_list_contributes_zero(self):
        result = self.ok("TC-ENG-010", "/match", dict(studentSkills=["Java"],
            requiredSkills=["Java"], niceToHaveSkills=[]))
        self.assertEqual(70, result["score"])

    def test_TC_ENG_011_REL_02_empty_required_skills_is400(self):
        status, result = call("TC-ENG-011", "/match", dict(studentSkills=[], requiredSkills=[], niceToHaveSkills=[]))
        self.assertEqual(400, status, result)
        self.assertEqual("requiredSkills", result.get("field"))

    def test_TC_ENG_012_APP_09_rank_by_score_then_gpa(self):
        result = self.ok("TC-ENG-012", "/rank", dict(seats=2,
            candidates=[candidate(1, 60, 4.0), candidate(2, 90, 3.0), candidate(3, 90, 3.5)]))
        self.assertEqual([3, 2, 1], result["ranked"])
        self.assertEqual([3, 2], result["aboveCut"])

    def test_TC_ENG_013_APP_09_earliest_submission_wins_tie(self):
        result = self.ok("TC-ENG-013", "/rank", dict(seats=1, candidates=[
            candidate(1, submitted="2026-11-14T10:00:00+03:00"),
            candidate(2, submitted="2026-11-14T09:00:00+03:00")]))
        self.assertEqual([2, 1], result["ranked"])
        self.assertEqual([2], result["aboveCut"])

    def test_TC_ENG_014_APP_09_final_tie_uses_id_ascending(self):
        result = self.ok("TC-ENG-014", "/rank", dict(seats=1, candidates=[candidate(2), candidate(1)]))
        self.assertEqual([1, 2], result["ranked"])

    def test_TC_ENG_015_REL_02_seats_zero_is400(self):
        status, result = call("TC-ENG-015", "/rank", dict(seats=0, candidates=[candidate(1)]))
        self.assertEqual(400, status, result)
        self.assertEqual("seats", result.get("field"))

    def test_TC_ENG_016_REL_02_candidate_limit(self):
        for count in [500, 501]:
            with self.subTest(count=count):
                status, result = call("TC-ENG-016", "/rank", dict(seats=1,
                    candidates=[candidate(i + 1) for i in range(count)]))
                self.assertEqual(200 if count == 500 else 400, status, result)
                if count == 500:
                    self.assertEqual(500, len(result["ranked"]))
                else:
                    self.assertEqual("candidates", result.get("field"))


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", default="tests/evidence/applications/engine-results.json")
    args = parser.parse_args()
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(ApplicationsEngineTests)
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    target = Path(args.output)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps({"executed_at_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
        "base_url": BASE, "tests": result.testsRun, "failures": len(result.failures),
        "errors": len(result.errors), "requests": RECORDS,
        "failure_details": [{"test": str(test), "traceback": trace} for test, trace in result.failures + result.errors]}, indent=2) + "\n")
    raise SystemExit(0 if result.wasSuccessful() else 1)

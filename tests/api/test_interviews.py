"""Run the Interviews API contract cases against the local Engine."""
import json
import sys
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

URL = "http://127.0.0.1:8081/api/v1/schedule/validate"
SUNDAY, MONDAY = "2026-11-29", "2026-11-30"


def slot(day, start, end):
    return {"start": f"{day}T{start}:00+03:00", "end": f"{day}T{end}:00+03:00"}


def cases():
    existing = slot(MONDAY, "10:00", "10:30")
    return [
        (1, SUNDAY, "09:00", "09:15", True, [], []),
        (2, SUNDAY, "09:00", "09:14", False, [], []),
        (3, SUNDAY, "09:00", "11:00", True, [], []),
        (4, SUNDAY, "09:00", "11:01", False, [], []),
        (5, MONDAY, "10:00", "10:30", True, [], []),
        (6, MONDAY, "07:30", "08:00", False, [], []),
        (7, MONDAY, "17:30", "18:30", False, [], []),
        (8, MONDAY, "17:30", "18:00", True, [], []),
        (9, MONDAY, "10:15", "10:45", False, [existing], []),
        (10, MONDAY, "10:30", "11:00", True, [existing], []),
        (14, MONDAY, "09:00", "09:30", True, [], []),
        (15, MONDAY, "07:30", "08:00", False, [], []),
        (16, MONDAY, "10:15", "10:45", False, [], [existing]),
    ]


def validation_cases():
    valid_slot = slot(MONDAY, "09:00", "09:30")
    missing_end = {"start": valid_slot["start"]}
    malformed_start = {**valid_slot, "start": "not-a-date-time"}
    return [
        (20, {"recruiterSlots": [], "studentSlots": []}, "candidate"),
        (21, {"candidate": missing_end}, "end"),
        (22, {"candidate": malformed_start}, "start"),
    ]


def check_validation(number, payload, field):
    request = Request(URL, data=json.dumps(payload).encode(), headers={"Content-Type": "application/json"})
    observation = {"id": f"INT-TC-{number:02d}", "input": payload,
                   "expected_http": 400, "expected_field": field}
    try:
        with urlopen(request, timeout=5) as response:
            observation.update(http=response.status, actual=response.read().decode(), status="Fail")
    except HTTPError as response:
        raw = response.read().decode(errors="replace")
        try:
            body = json.loads(raw)
        except ValueError:
            body = raw
        path = body.get("field") if isinstance(body, dict) else None
        names_field = isinstance(path, str) and path in {field, f"candidate.{field}"}
        valid = response.code == 400 and names_field
        observation.update(http=response.code, actual=body, status="Pass" if valid else "Fail")
    except (URLError, TimeoutError) as error:
        observation.update(error=str(error), status="Blocked")
    return observation


def main():
    results = []
    for number, day, start, end, expected, recruiters, students in cases():
        payload = {"candidate": slot(day, start, end), "recruiterSlots": recruiters, "studentSlots": students}
        request = Request(URL, data=json.dumps(payload).encode(), headers={"Content-Type": "application/json"})
        observation = {"id": f"INT-TC-{number:02d}", "input": payload, "expected_valid": expected}
        try:
            with urlopen(request, timeout=5) as response:
                result = json.load(response)
                observation.update(http=response.status, actual=result,
                                   status="Pass" if result.get("valid") is expected else "Fail")
        except HTTPError as exc:
            observation.update(http=exc.code, actual=exc.read().decode(errors="replace"), status="Fail")
        except (URLError, TimeoutError, ValueError) as exc:
            observation.update(error=str(exc), status="Blocked")
        results.append(observation)
    results.extend(check_validation(*case) for case in validation_cases())
    print(json.dumps(results, indent=2))
    return 0 if all(r["status"] == "Pass" for r in results) else 1


if __name__ == "__main__":
    sys.exit(main())

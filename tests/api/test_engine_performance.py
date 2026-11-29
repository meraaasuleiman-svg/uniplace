"""Serial warm-run PERF-02 benchmark against the local Engine."""
import json
import math
import sys
from urllib.error import URLError

from test_applications_engine import RECORDS, call, candidate, eligibility


def measure(name, request, limit_ms, valid, samples=20, warmups=3):
    elapsed = []
    rejected = []
    try:
        for index in range(samples + warmups):
            status, result = call("PERF-02", name, request)
            if index < warmups:
                if status != 200 or not valid(result):
                    return {"endpoint": name, "status": "Blocked", "warmup_http": status}
                continue
            if status == 200 and valid(result):
                elapsed.append(RECORDS[-1]["elapsed_ms"])
            else:
                rejected.append(status)
    except (OSError, URLError) as error:
        return {"endpoint": name, "status": "Blocked", "samples_ms": elapsed, "error": str(error)}
    p95 = sorted(elapsed)[math.ceil(0.95 * len(elapsed)) - 1] if elapsed else None
    return {"endpoint": name, "warmups": warmups, "samples_ms": elapsed, "invalid_statuses": rejected,
            "p95_ms": p95, "limit_ms": limit_ms,
            "status": "Pass" if len(elapsed) == samples and p95 <= limit_ms else "Fail"}


def main():
    cases = [
        ("/eligibility", eligibility(), 200, lambda result: result.get("eligible") is True),
        ("/match", {"studentSkills": ["Java", "Git"], "requiredSkills": ["Java", "SQL"],
                    "niceToHaveSkills": ["Git"]}, 200, lambda result: result.get("score") == 65),
        ("/rank", {"seats": 10, "candidates": [candidate(i) for i in range(1, 201)]}, 500,
         lambda result: result.get("ranked") == list(range(1, 201))
         and result.get("aboveCut") == list(range(1, 11))),
    ]
    results = [measure(*case) for case in cases]
    print(json.dumps(results, indent=2))
    return 0 if all(result["status"] == "Pass" for result in results) else 1


if __name__ == "__main__":
    sys.exit(main())

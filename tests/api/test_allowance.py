"""OFF-05 black-box tests for POST /api/v1/allowance (Engine must be running on 127.0.0.1:8081).
Run:  python tests/api/test_allowance.py
Expected values come from an independent oracle written from engine/openapi.yaml, not from the Engine."""
import json, sys, calendar, urllib.request, urllib.error
from datetime import date, timedelta
from decimal import Decimal, ROUND_HALF_UP, getcontext
getcontext().prec = 40
URL = "http://127.0.0.1:8081/api/v1/allowance"

def add_months(d, k):
    y, m = divmod(d.month - 1 + k, 12)
    return y + d.year, m + 1

def period_end(s, k):                      # last day of month number k (1-based)
    y, m = add_months(s, k)
    last = calendar.monthrange(y, m)[1]
    if s.day <= last:
        return date(y, m, s.day) - timedelta(days=1)
    return date(y, m, last)

def oracle(r):
    s, e = date.fromisoformat(r["startDate"]), date.fromisoformat(r["endDate"])
    k = 0
    while period_end(s, k + 1) <= e:
        k += 1
    rest = (e - period_end(s, k)).days if k else (e - s).days + 1
    months = Decimal(k) + Decimal(rest) / 30
    A = Decimal(str(r["monthlyAllowance"]))
    ts = Decimal(str(r.get("transportSupplement", 300)))
    cap = Decimal(str(r.get("monthlyCap", 5000)))
    pr = Decimal(str(r.get("penaltyRate", 0.05)))
    pc = Decimal(str(r.get("penaltyCap", 0.20)))
    base = A * months
    tr = ts * months if r["weeklyHours"] >= 30 else Decimal(0)
    sub = base + tr
    mt = ts if r["weeklyHours"] >= 30 else Decimal(0)
    over = A + mt - cap
    if over > 0:
        sub -= over * months
    weeks = -(-r["lateDays"] // 7)
    sub -= sub * min(pc, pr * weeks)
    return float(sub.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))

def call(body):
    req = urllib.request.Request(URL, json.dumps(body).encode(), {"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=10) as f:
            return f.status, json.loads(f.read())
    except urllib.error.HTTPError as ex:
        try:
            body = json.loads(ex.read())
        except (ValueError, UnicodeError):
            body = None
        return ex.code, body

def base(**kw):
    b = dict(monthlyAllowance=1000, startDate="2026-01-01", endDate="2026-01-31", weeklyHours=20, lateDays=0)
    b.update(kw); return b

VALID = {
 "OFF-TC-01 one full month, no extras":      base(),
 "OFF-TC-02 three full months":              base(endDate="2026-03-31"),
 "OFF-TC-03 one-day placement":              base(endDate="2026-01-01"),
 "OFF-TC-04 half month (15 days)":           base(endDate="2026-01-15"),
 "OFF-TC-05 weeklyHours 29 (no transport)":  base(weeklyHours=29),
 "OFF-TC-06 weeklyHours 30 (transport)":     base(weeklyHours=30),
 "OFF-TC-07 cap exceeded (4800+300)":        base(monthlyAllowance=4800, weeklyHours=31),
 "OFF-TC-08 cap exactly met (4700+300)":     base(monthlyAllowance=4700, weeklyHours=31),
 "OFF-TC-09 lateDays 1 (1 started week)":    base(lateDays=1),
 "OFF-TC-10 lateDays 7 (still 1 week)":      base(lateDays=7),
 "OFF-TC-11 lateDays 8 (2 weeks)":           base(lateDays=8),
 "OFF-TC-12 lateDays 28 (4 weeks = cap)":    base(lateDays=28),
 "OFF-TC-13 lateDays 29 (above cap)":        base(lateDays=29),
 "OFF-TC-14 start 31 Jan, end 28 Feb":       base(startDate="2026-01-31", endDate="2026-02-28"),
 "OFF-TC-15 leap start 29 Feb 2028":         base(startDate="2028-02-29", endDate="2028-03-28"),
 "OFF-TC-16 rounding half up (10.05 x 1/30)": base(monthlyAllowance=10.05, endDate="2026-01-01"),
 "OFF-TC-17 month + remaining days":         base(endDate="2026-02-10"),
 "OFF-TC-18 allowance 0":                    base(monthlyAllowance=0),
 "OFF-TC-19 allowance 5000 + hours 40":      base(monthlyAllowance=5000, weeklyHours=40, lateDays=10),
}
INVALID = {
 "OFF-TC-20 end before start":      base(startDate="2026-02-01", endDate="2026-01-01"),
 "OFF-TC-21 weeklyHours 9":         base(weeklyHours=9),
 "OFF-TC-22 weeklyHours 41":        base(weeklyHours=41),
 "OFF-TC-23 allowance 5001":        base(monthlyAllowance=5001),
 "OFF-TC-24 allowance negative":    base(monthlyAllowance=-1),
 "OFF-TC-25 lateDays negative":     base(lateDays=-1),
}

INVALID_FIELDS = {
    "OFF-TC-20": "endDate",
    "OFF-TC-21": "weeklyHours",
    "OFF-TC-22": "weeklyHours",
    "OFF-TC-23": "monthlyAllowance",
    "OFF-TC-24": "monthlyAllowance",
    "OFF-TC-25": "lateDays",
}


def main():
    fails = 0
    for name, body in VALID.items():
        code, res = call(body)
        exp = oracle(body)
        got = res.get("total") if code == 200 and isinstance(res, dict) else None
        ok = code == 200 and got is not None and abs(got - exp) < 0.0051
        fails += not ok
        print(("PASS " if ok else "FAIL ") + name, f"| expected {exp} | actual {got} (HTTP {code})")
    for name, body in INVALID.items():
        code, result = call(body)
        expected_field = INVALID_FIELDS[name.split()[0]]
        actual_field = result.get("field") if isinstance(result, dict) else None
        ok = code == 400 and actual_field == expected_field
        fails += not ok
        print(("PASS " if ok else "FAIL ") + name,
              f"| expected HTTP 400 field={expected_field} | actual HTTP {code} field={actual_field}")
    print(f"\n{len(VALID)+len(INVALID)-fails} passed, {fails} failed")
    sys.exit(1 if fails else 0)

if __name__ == "__main__":
    main()

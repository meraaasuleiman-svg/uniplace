"""Collect portable Applications execution evidence, without XML system properties."""
import datetime as dt
import hashlib
import json
import platform
from pathlib import Path
import re
import subprocess
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[2]
OUTPUT = ROOT / "tests/evidence/applications"
OUTPUT.mkdir(parents=True, exist_ok=True)
entries = []
files = sorted((ROOT / "portal/target/surefire-reports").glob("TEST-*.xml"))
if not files:
    raise SystemExit("No Surefire XML found; execute the Portal tests first.")
for path in files:
    root = ET.parse(path).getroot()
    for case in root.findall("testcase"):
        failure = case.find("failure")
        error = case.find("error")
        skipped = case.find("skipped")
        status = "Fail" if failure is not None else "Blocked" if error is not None else "Skipped" if skipped is not None else "Pass"
        detail = failure if failure is not None else error
        match = re.search(r"TC_APP_(\d+)", case.attrib["name"])
        entries.append({"class": case.attrib["classname"], "test": case.attrib["name"],
            "case": "TC-APP-" + match.group(1) if match else None,
            "status": status, "seconds": float(case.attrib.get("time", 0)),
            "failure_message": detail.attrib.get("message", "") if detail is not None else None,
            "failure_trace": detail.text if detail is not None else None,
            "report": path.name, "report_modified_at_utc": dt.datetime.fromtimestamp(path.stat().st_mtime, dt.timezone.utc).isoformat()})

def counts(rows):
    return {"tests": len(rows), **{name.lower(): sum(r["status"] == name for r in rows)
        for name in ["Pass", "Fail", "Blocked", "Skipped"]}}

ours = [r for r in entries if r["case"]]
vendor = [r for r in entries if not r["case"]]
coverage = []
coverage_file = ROOT / "portal/target/site/jacoco/jacoco.xml"
if coverage_file.exists():
    for package in ET.parse(coverage_file).getroot().findall("package"):
        for counter in package.findall("counter"):
            if counter.attrib["type"] in ["LINE", "BRANCH"]:
                missed, covered = int(counter.attrib["missed"]), int(counter.attrib["covered"])
                coverage.append({"package": package.attrib["name"], "type": counter.attrib["type"],
                    "covered": covered, "missed": missed,
                    "percent": round(100 * covered / (covered + missed), 2) if covered + missed else None})
hash_paths = [p for p in ROOT.glob("portal/src/test/java/**/Applications*Test.java")]
hash_paths += [ROOT / "tests/api/test_applications_engine.py", ROOT / "engine/uniplace-engine.jar", ROOT / "engine/openapi.yaml"]
hashes = {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest() for p in hash_paths}
summary = {"collected_at_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
    "head_at_collection": subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip(),
    "vendor_source_commit": "7fe7e2dbdd9e8c1d0beaf51f5b1e7c9848efcd84",
    "platform": platform.platform(), "machine": platform.machine(),
    "java_test_runtime": "Temurin 17.0.21+9", "test_artifact_sha256": hashes,
    "portal_all": counts(entries), "portal_applications": counts(ours), "portal_vendor": counts(vendor),
    "portal_test_cases": entries, "coverage": coverage}
engine_file = OUTPUT / "engine-results.json"
if engine_file.exists():
    engine = json.loads(engine_file.read_text())
    failed = {r["test"].split(" (")[0] for r in engine["failure_details"] if "FAIL" in r["traceback"] or "AssertionError" in r["traceback"]}
    blocked = {r["test"].split(" (")[0] for r in engine["failure_details"] if "AssertionError" not in r["traceback"]}
    summary["engine"] = {"tests": engine["tests"], "failed_test_methods": len(failed),
        "blocked_test_methods": len(blocked), "pass": engine["tests"] - len(failed | blocked),
        "assertion_failures_including_subtests": engine["failures"], "errors": engine["errors"],
        "executed_at_utc": engine["executed_at_utc"]}
(OUTPUT / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")
print(json.dumps({k: v for k, v in summary.items() if k in ["portal_all", "portal_applications", "portal_vendor", "engine"]}, indent=2))

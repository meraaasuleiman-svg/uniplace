"""Measure the supplied Engine's rank response at the configured workload sizes."""
import argparse
import hashlib
import json
import math
from pathlib import Path
import platform
import subprocess
import time
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


def candidate(number):
    return {"applicationId": number, "score": 70, "gpa": 3.0,
            "submittedAt": "2026-11-14T09:00:00+03:00"}


def request_once(url, payload, count, timeout, phase):
    request = Request(url, data=payload, headers={"Content-Type": "application/json"})
    started = time.perf_counter()
    try:
        with urlopen(request, timeout=timeout) as response:
            status = response.status
            result = json.load(response)
        ranked_count = len(result.get("ranked", []))
        above_cut_count = len(result.get("aboveCut", []))
        outcome = {"status": "complete" if status == 200 and ranked_count == count else "invalid_response",
                   "http": status, "ranked_count": ranked_count, "above_cut_count": above_cut_count}
    except HTTPError as error:
        outcome = {"status": "http_error", "http": error.code}
    except (TimeoutError, URLError) as error:
        timed_out = isinstance(error, TimeoutError) or isinstance(getattr(error, "reason", None), TimeoutError)
        outcome = {"status": "timeout" if timed_out else "transport_error"}
    return {"phase": phase, **outcome, "elapsed_ms": round((time.perf_counter() - started) * 1000, 2)}


def wait_healthy(process, url):
    for _ in range(100):
        if process.poll() is not None:
            break
        try:
            with urlopen(url, timeout=1) as response:
                if response.status == 200:
                    return
        except OSError:
            time.sleep(.1)
    raise RuntimeError("Local Engine did not start")


def measure(java, jar, port, count, timeout, samples):
    base = f"http://127.0.0.1:{port}/api/v1"
    payload = json.dumps({"seats": 10, "candidates": [candidate(i) for i in range(1, count + 1)]}).encode()
    observations = []
    with subprocess.Popen([java, "-jar", str(jar), str(port)], stdout=subprocess.DEVNULL,
                          stderr=subprocess.DEVNULL) as engine:
        try:
            wait_healthy(engine, base + "/health")
            for index in range(samples + 3):
                phase = "warmup" if index < 3 else "sample"
                observation = request_once(base + "/rank", payload, count, timeout, phase)
                observations.append(observation)
                if (index + 1) % 5 == 0:
                    print(f"{count} candidates: {index + 1} requests completed", flush=True)
                if observation["status"] != "complete":
                    break
        finally:
            engine.terminate()
            try:
                engine.wait(timeout=3)
            except subprocess.TimeoutExpired:
                engine.kill()
                engine.wait()
    timings = sorted(o["elapsed_ms"] for o in observations if o["phase"] == "sample" and o["status"] == "complete")
    p95 = timings[math.ceil(.95 * len(timings)) - 1] if len(timings) == samples else None
    return {"candidates": count, "p95_ms": p95, "measured_successes": len(timings), "observations": observations}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--java", default="java")
    parser.add_argument("--jar", type=Path, default=Path("engine/uniplace-engine.jar"))
    parser.add_argument("--port", type=int, default=18081)
    parser.add_argument("--timeout", type=float, default=30)
    parser.add_argument("--samples", type=int, default=20)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    metadata = {"engine_sha256": hashlib.sha256(args.jar.read_bytes()).hexdigest(),
                "java": subprocess.check_output([args.java, "-version"], stderr=subprocess.STDOUT, text=True).splitlines()[0],
                "platform": f"{platform.system()} {platform.machine()}",
                "timeout_seconds": args.timeout, "target_samples_per_workload": args.samples,
                "warmups_per_workload": 3, "results": []}
    for count in (50, 100, 150, 200):
        result = measure(args.java, args.jar, args.port, count, args.timeout, args.samples)
        metadata["results"].append(result)
        args.output.write_text(json.dumps(metadata, indent=2) + "\n")
        print(count, result["p95_ms"], result["observations"][-1], flush=True)


if __name__ == "__main__":
    main()

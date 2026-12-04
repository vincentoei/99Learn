"""Fixed issue #7 evaluation. Fixtures are free; --live makes at most six attempts.

No retries. Outputs are create-only so reruns cannot silently replace evidence.
"""
import argparse
import asyncio
import hashlib
import json
import os
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))


def write(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("x") as output:
        output.write(json.dumps(data, indent=2) + "\n")


async def live(cases, destination):
    # Import loads the same server-only configuration as the real app.
    from live_probe import run_probe
    import httpx

    async def budget():
        async with httpx.AsyncClient(timeout=20) as client:
            response = await client.get(
                "https://openrouter.ai/api/v1/key",
                headers={"Authorization": "Bearer " + os.environ["OPENROUTER_API_KEY"]},
            )
            response.raise_for_status()
            data = response.json()["data"]
            return {k: data.get(k) for k in ("limit", "limit_remaining", "usage", "limit_reset")}

    before = await budget()
    if not isinstance(before["limit"], (int, float)) or not 0 < before["limit"] <= 2.5:
        raise SystemExit("Require an existing lifetime key cap no higher than US$2.50.")
    if before["limit_reset"] is not None or (before["limit_remaining"] or 0) < 0.5:
        raise SystemExit("Require a lifetime cap and US$0.50 remaining headroom.")
    record = {
        "kind": "live_retrieval_evaluation", "started_at": datetime.now(timezone.utc).isoformat(),
        "base_commit": subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip(),
        "working_tree_notice": "May include uncommitted issue #7 changes; exact outgoing prompts/settings are retained per attempt.",
        "pipeline_sha256": hashlib.sha256((ROOT / "backend/pipeline.py").read_bytes()).hexdigest(),
        "budget_before": before, "stop_after_reported_usd": 0.30,
        "maximum_attempts": 6, "maximum_calls_per_attempt": 5,
        "results": [], "reported_cost_usd": 0,
    }
    # Save a checkpoint after every attempt. A failed process leaves inspectable results.
    write(destination / "live-checkpoint.json", record)
    for case in cases[:6]:
        if record["reported_cost_usd"] >= 0.30:
            record["stopped_reason"] = "Reported cost stop threshold reached"
            break
        attempt = await run_probe(case["request"])
        write(destination / (case["id"] + ".json"), attempt)
        calls = attempt["response"].get("quiz", attempt["response"]).get("metadata", {}).get("calls", [])
        costs = [c.get("usage", {}).get("cost") for c in calls]
        cost = sum(v for v in costs if isinstance(v, (int, float)))
        record["reported_cost_usd"] += cost
        result = {
            "id": case["id"], "artifact": case["id"] + ".json",
            "http_status": attempt["http_status"], "outcome": attempt["response"]["outcome"],
            "elapsed_ms": attempt["elapsed_ms"], "paid_attempts": len(attempt["provider_records"]),
            "reported_cost_usd": cost, "cost_complete": len(costs) == len(attempt["provider_records"]) and all(isinstance(v, (int, float)) for v in costs),
            "questions_published": len(attempt["response"].get("quiz", {}).get("questions", [])),
        }
        record["results"].append(result)
        print(json.dumps(result), flush=True)
        (destination / "live-checkpoint.json").write_text(json.dumps(record, indent=2) + "\n")
        if not result["cost_complete"] or result["paid_attempts"] > 5:
            record["stopped_reason"] = "Missing cost metadata or exceeded call allowance; manual budget investigation required"
            break
    record["budget_after"] = await budget()
    record["billing_notice"] = "Reported call costs and delayed key counters are separate observations, not a reconciled invoice. Prior retired-key/account spending cannot be established from this key. This runner does not enforce account-wide or concurrent spending."
    write(destination / "live-summary.json", record)


def fixtures(cases, destination):
    results = []
    for case in cases:
        with tempfile.TemporaryDirectory() as temporary:
            xml = Path(temporary) / "result.xml"
            process = subprocess.run([sys.executable, "-m", "pytest", "-q", case["test"], "--junitxml", str(xml)], cwd=ROOT / "backend", capture_output=True, text=True)
            tests = ET.parse(xml).findall(".//testcase") if xml.exists() else []
            results.append({
                **case, "exit_code": process.returncode,
                "tests": [{"name": t.attrib["name"], "seconds": float(t.attrib.get("time", 0)), "outcome": "failed" if t.find("failure") is not None or t.find("error") is not None else "skipped" if t.find("skipped") is not None else "passed"} for t in tests],
                "output": process.stdout + process.stderr,
            })
    write(destination / "fixtures.json", {"kind": "controlled_provider_boundary_fixtures", "checked_at": datetime.now(timezone.utc).isoformat(), "clock": "Temporal cases fix 2026-12-04 UTC inside the existing tests", "results": results})
    print(json.dumps({"fixture_groups": len(results), "test_cases": sum(len(r["tests"]) for r in results), "failed_groups": sum(r["exit_code"] != 0 for r in results)}))
    if any(r["exit_code"] for r in results):
        raise SystemExit(1)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--live", action="store_true", help="Explicitly authorize paid evaluation")
    parser.add_argument("--output", type=Path, required=True, help="New directory for this run")
    args = parser.parse_args()
    if args.output.exists():
        raise SystemExit("Output directory already exists; use a new run directory.")
    args.output.mkdir(parents=True)
    suite = json.loads((ROOT / "docs/evaluation/cases.json").read_text())
    if args.live:
        asyncio.run(live(suite["live"], args.output))
    else:
        fixtures(suite["fixtures"], args.output)

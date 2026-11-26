"""Portable benchmark runner. Run without Python -O so validation remains enabled."""
import argparse
import csv
import hashlib
import json
import os
import platform
import shutil
import sqlite3
import subprocess
import sys
from time import perf_counter
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent
JOBS = {
    "flask_sweep": ("sweep.py", "summarize.py"),
    "nyc_sweep": ("sweep.py", "summarize.py"),
    "synthetic": ("synthetic.py", None),
    "global": ("run.py", "analyze.py"),
    "local": ("local.py", "summarize.py"),
    "read_write": ("mixed.py", "summarize_mixed.py"),
    "scale": ("scale.py", "analyze_scale.py"),
    "objects": ("objects.py", "analyze_objects.py"),
    "profile": ("profile_delta.py", None),
}
FULL_ROWS = {"flask_sweep": 2100, "nyc_sweep": 1350, "synthetic": 2400, "global": 540, "local": 2430, "read_write": 840,
             "scale": 432, "objects": 360, "profile": 18}
SMOKE_ROWS = {"flask_sweep": 120, "nyc_sweep": 180, "synthetic": 80, "global": 16, "local": 72, "read_write": 240,
              "scale": 32, "objects": 144, "profile": 4}


def check_inputs():
    hashes = json.loads((ROOT / "data" / "sha256.json").read_text())
    for name, expected in hashes.items():
        if hashlib.sha256((ROOT / "data" / name).read_bytes()).hexdigest() != expected:
            raise ValueError(f"Input checksum mismatch: {name}")


def environment(workspace, profile, job):
    env = os.environ.copy()
    # Ignore inherited experimental settings, which otherwise silently alter the protocol.
    for name in list(env):
        if name.startswith("JSON_LABELS_"):
            del env[name]
    env["PYTHONPATH"] = os.pathsep.join(map(str, (
        workspace, ROOT / "experiments" / "read_write")))
    env["PYTHONUNBUFFERED"] = "1"
    env["PYTHONUTF8"] = "1"
    if profile == "smoke":
        values = {"REPEATS": 2, "LEVELS": [0, 64]}
        if job in ("scale", "objects"):
            values.update(SIZES=[1024, 4096], PAYLOADS=[0, 64])
            if job == "objects":
                values["REPEATS"] = 9  # Enables the exact median confidence interval.
        for name, value in values.items():
            env["JSON_LABELS_" + name] = json.dumps(value)
        env.update(JSON_LABELS_SWEEP_REPEATS="2", JSON_LABELS_STEPS="1")
        env.update(JSON_LABELS_PROFILE_REPEATS="2", JSON_LABELS_PROFILE_SIZE="4096")
    return env


def execute(script, args, directory, env, output, log):
    # Child asserts also enforce semantic and index consistency.
    with output.open("w", encoding="utf-8", newline="") as stdout, log.open("a", encoding="utf-8") as stderr:
        subprocess.run([sys.executable, str(script), *map(str, args)], cwd=directory,
                       env=env, stdout=stdout, stderr=stderr, check=True)


def run_job(job, profile, target):
    started = perf_counter()
    directory = target / job
    directory.mkdir()
    source = ROOT / "experiments" / ("objects" if job == "profile" else job)
    workspace = directory / "code"
    shutil.copytree(source, workspace)
    env = environment(workspace, profile, job)
    script, analyzer = JOBS[job]
    args = []
    if job in ("global", "local", "read_write"):
        args = [ROOT / "data" / name for name in ("github_issues.json", "nyc311_200.json")]
    if job in ("flask_sweep", "nyc_sweep"):
        args = [ROOT / "data" / ("github_issues.json" if job == "flask_sweep" else "nyc311_200.json")]
    execute(workspace / script, args, directory, env, directory / "measurements.partial.csv",
            directory / "run.log")
    with (directory / "measurements.partial.csv").open(newline="", encoding="utf-8") as source_csv:
        rows = list(csv.DictReader(source_csv))
    expected = (SMOKE_ROWS if profile == "smoke" else FULL_ROWS)[job]
    if len(rows) != expected:
        raise ValueError(f"{job}: expected {expected} rows, received {len(rows)}")
    (directory / "measurements.partial.csv").rename(directory / "measurements.csv")
    if analyzer:
        analyze_args = [] if job == "global" else [directory / "measurements.csv"]
        execute(workspace / analyzer, analyze_args, directory, env,
                directory / "summary.csv", directory / "run.log")
    elif job == "profile":
        pairs = {(r["repeat"], r["scheme"]) for r in rows}
        assert len(pairs) == expected
        assert {r["scheme"] for r in rows} == {"dde", "dewey"}
    return {"rows": len(rows), "status": "validated",
            "elapsed_seconds": round(perf_counter() - started, 3)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--profile", choices=("smoke", "full"), default="smoke")
    parser.add_argument("--only", nargs="+", choices=JOBS, default=list(JOBS))
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    if sys.version_info < (3, 10) or not __debug__:
        parser.error("Use Python 3.10+ with assertions enabled (without -O)")
    check_inputs()
    folder = args.output or ROOT / "runs" / (
        datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ") + "-" + args.profile)
    folder = folder.resolve()
    folder.mkdir(parents=True, exist_ok=False)
    report = {"profile": args.profile, "python": sys.version, "sqlite": sqlite3.sqlite_version,
              "platform": platform.platform(), "machine": platform.machine(),
              "processor": platform.processor(), "jobs": {}, "status": "running",
              "input_sha256": json.loads((ROOT / "data" / "sha256.json").read_text()),
              "source_sha256": {str(path.relative_to(ROOT)).replace(os.sep, "/"):
                                hashlib.sha256(path.read_bytes()).hexdigest()
                                for path in sorted((ROOT / "experiments").rglob("*.py"))}}
    try:
        for job in args.only:
            print(f"Running {job} ({args.profile})...", flush=True)
            report["jobs"][job] = run_job(job, args.profile, folder)
            print(f"  validated {report['jobs'][job]['rows']} rows", flush=True)
        report["status"] = "validated"
    except Exception as error:
        report["status"] = "failed"
        report["error"] = str(error)
        raise
    finally:
        (folder / "report.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
        print(f"Results: {folder}", flush=True)


if __name__ == "__main__":
    main()

"""Recompute published summaries from the frozen raw measurements."""
import csv
import subprocess
import sys
from pathlib import Path

from reproduce import ROOT, check_inputs, environment

ANALYZERS = {"global": "analyze.py", "local": "summarize.py", "read_write": "summarize_mixed.py",
             "scale": "analyze_scale.py", "objects": "analyze_objects.py",
             "flask_sweep": "summarize.py", "nyc_sweep": "summarize.py"}


def main():
    check_inputs()
    for job, analyzer in ANALYZERS.items():
        paths = [ROOT / "reference" / job]
        if job == "global":
            paths = [paths[0] / system for system in ("linux", "windows")]
        for directory in paths:
            args = [] if job == "global" else [directory / "measurements.csv"]
            result = subprocess.check_output(
                [sys.executable, str(ROOT / "experiments" / job / analyzer), *map(str, args)],
                cwd=directory, env=environment(ROOT / "experiments" / job, "full", job),
                text=True, encoding="utf-8")
            # CSV parsing ignores platform newline differences. Numeric strings remain exact.
            expected = list(csv.reader((directory / "summary.csv").read_text(encoding="utf-8-sig").splitlines()))
            actual = list(csv.reader(result.splitlines()))
            if expected != actual:
                raise ValueError(f"Reference summary differs: {directory}")
            print(f"Validated {directory.relative_to(ROOT)}", flush=True)
    for name in ("measurements.csv", "windows.csv"):
        with (ROOT / "reference" / "synthetic" / name).open(newline="", encoding="utf-8-sig") as file:
            records = list(csv.DictReader(file))
        expected = {(name, str(repeat), str(step))
                    for name in ("region", "dewey", "ordpath", "dynamic-region", "prime",
                                 "pointer", "hash", "dde", "qed", "stable-path")
                    for repeat in range(3) for step in range(80)}
        identities = [(r["scheme"], r["repetition"], r["step"]) for r in records]
        assert len(identities) == len(set(identities)) == 2400
        assert set(identities) == expected
        for row in records:
            assert int(row["total_ns"]) == sum(int(row[key]) for key in
                                                ("edit_ns", "label_ns", "index_ns"))
        print(f"Validated reference/synthetic/{name}")
    print("Frozen inputs and all published paired/sweep summaries validated.")


if __name__ == "__main__":
    main()
